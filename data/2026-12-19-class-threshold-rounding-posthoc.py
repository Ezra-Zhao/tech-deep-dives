"""Posthoc for 2026-12-19 class-threshold rounding bench.
- replication check vs 2026-12-06 round arm (clean bud recall per scale)
- nearest contour areas around the round threshold per scale (clean+cluttered,
  contours >= min_area after morphology): max below, min at/above, gap,
  counts in wider bands [thr-k, thr+k)
- migration summary from bench json
Usage: .venv/bin/python <this> <repo> <bench_json> <floor_bench_json> <out_json>
"""
import json, math, os, sys
import numpy as np
import cv2

REPO = sys.argv[1]
BENCH = sys.argv[2]
FLOOR = sys.argv[3]
OUT = sys.argv[4]
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_classthr_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
SCALES = [0.30, 0.22, 0.18, 0.15, 0.12, 0.10]
COLORS = {"pink": (147, 20, 255), "white": (245, 245, 245), "yellow": (0, 215, 255), "blue": (255, 0, 0)}
SUB_R = [3, 4, 5, 6]; MID_R = [7, 10]; LARGE_R = [14]

def odd_kernel(s):
    k = int(round(7 * s))
    if k % 2 == 0: k += 1
    return max(3, k)

def contours_of(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts]

def plant_clutter(img, objects, seed):
    rng = np.random.default_rng(90000 + seed)
    h, w = img.shape[:2]
    out = img.copy(); placed = []
    plan = []; vis = ["pink", "white", "yellow"]; idx = 0
    for r in SUB_R + MID_R + LARGE_R:
        for shape in ("circle", "square"):
            for _ in range(4):
                plan.append((r, vis[idx % 3], shape, False)); idx += 1
    for _ in range(8):
        plan.append((10, "blue", "circle", True))
    for r, colour, shape, control in plan:
        ok = False
        for _ in range(600):
            cx = int(rng.integers(30 + r, w - 30 - r)); cy = int(rng.integers(30 + r, h - 30 - r))
            if any(math.hypot(cx - o["cx"], cy - o["cy"]) <= o["r"] + r + 20 for o in objects): continue
            if any(math.hypot(cx - x, cy - y) <= rr + r + 20 for x, y, rr in placed): continue
            ok = True; break
        if not ok: continue
        placed.append((cx, cy, r)); bgr = COLORS[colour]
        if shape == "circle": cv2.circle(out, (cx, cy), r, bgr, -1)
        else:
            side = int(round(r * math.sqrt(math.pi)))
            cv2.rectangle(out, (cx - side // 2, cy - side // 2), (cx - side // 2 + side, cy - side // 2 + side), bgr, -1)
    return out

bench = json.load(open(BENCH))
floorb = json.load(open(FLOOR))
R = {"replication": {}, "nearest": {}, "migration_total": {}}

for s in SCALES:
    key = f"s={s}"
    cur = bench["curve"][key]["round"]["clean"]["bud_recall"] if "bud_recall" in bench["curve"][key]["round"]["clean"] else None
    # pooled clean bud_recall stored at entry level in bench main loop? It is in entry clean dict via cp (pooled) - bud_recall overwritten
    cur = bench["curve"][key]["round"]["clean"].get("bud_recall")
    old = floorb["curve"][key]["round"]["clean"].get("bud_recall")
    R["replication"][key] = {"cur": cur, "old_2026_12_06": old, "match": cur == old}

mig_tot = {"clean_flips": 0, "cluttered_flips": 0, "missing": 0}
for s in SCALES:
    for mode, v in bench["migration"][f"s={s}"].items():
        mig_tot["clean_flips"] += v["clean"]["flips"]
        mig_tot["cluttered_flips"] += v["cluttered"]["flips"]
        mig_tot["missing"] += v["clean"]["missing"] + v["cluttered"]["missing"]
R["migration_total"] = mig_tot

bases = []
for seed, nb, nd in ORIG:
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    img = cv2.imread(p)
    bases.append((seed, img, truth["objects"]))
clut = [(seed, plant_clutter(img, objs, seed)) for seed, img, objs in bases]

for s in SCALES:
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern = odd_kernel(s)
    min_area = max(1, int(round(120 * s * s)))
    thr = int(round(900 * s * s))
    areas = []
    for seed, img, objs in bases:
        small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        areas += [a for _, a in contours_of(small, kern) if a >= min_area]
    for (seed, img, objs), (_, cimg) in zip(bases, clut):
        small = cv2.resize(cimg, (w, h), interpolation=cv2.INTER_AREA)
        areas += [a for _, a in contours_of(small, kern) if a >= min_area]
    below = [a for a in areas if a < thr]
    above = [a for a in areas if a >= thr]
    R["nearest"][f"s={s}"] = {
        "thr_round": thr, "n_contours": len(areas),
        "max_below": max(below) if below else None,
        "min_at_above": min(above) if above else None,
        "gap_below_to_thr": round(thr - max(below), 1) if below else None,
        "gap_thr_to_above": round(min(above) - thr, 1) if above else None,
        "in_band_pm1": sum(1 for a in areas if thr - 1 <= a < thr + 1),
        "in_band_pm2": sum(1 for a in areas if thr - 2 <= a < thr + 2),
        "in_band_pm5": sum(1 for a in areas if thr - 5 <= a < thr + 5),
    }
    print(f"s={s}", R["nearest"][f"s={s}"], flush=True)

json.dump(R, open(OUT, "w"), indent=2, ensure_ascii=False)
print(json.dumps(R, indent=2, ensure_ascii=False))
