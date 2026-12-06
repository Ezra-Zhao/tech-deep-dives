"""Square-tail widening factorial bench (2026-12-05).

Topic pool #31: isolate the two candidate mechanisms behind the r=6
square tail widening of 2026-11-19 sec 3.4 -- INTER_AREA resampling
jitter vs odd(7s) kernel scaling -- in a 2x2 factorial:
  A resampled x scaled kernel (replication of 2026-11-19)
  B resampled x fixed kernel 7
  C native-drawn-at-small-frame x scaled kernel
  D native-drawn-at-small-frame x fixed kernel 7
Design frozen in data/2026-12-05-square-tail-factorial-prereg.md.
Usage: .venv/bin/python <this> <repo> <out_json>
Progress appended to <out_json>.progress.jsonl.
"""
import json, math, os, sys
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-05-square-tail-factorial-bench.json"
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_squaretail_bench"
os.makedirs(WORK, exist_ok=True)

from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
BASE_MIN, BASE_KERNEL = 120, 7
SCALES = [1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.22]
COLORS = {"pink": (147, 20, 255), "white": (245, 245, 245), "yellow": (0, 215, 255),
          "blue": (255, 0, 0)}
SUB_R = [3, 4, 5, 6]
MID_R = [7, 10]
LARGE_R = [14]


def odd_kernel(s):
    k = int(round(BASE_KERNEL * s))
    if k % 2 == 0:
        k += 1
    return max(3, k)


def eff_floor(s, m=0.0):
    return max(1, int(round(BASE_MIN * s * s * (1 + m))))


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def load_scene(seed, nb, nd):
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    return cv2.imread(p), truth["objects"]


def contours_of(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts]


def stratum(r, control=False):
    if control:
        return "control_blue"
    if r in SUB_R:
        return "subfloor"
    if r in MID_R:
        return "mid"
    return "large"


def plant_clutter(img, objects, seed):
    """Verbatim from 2026-11-19 bench."""
    rng = np.random.default_rng(90000 + seed)
    h, w = img.shape[:2]
    out = img.copy()
    items = []
    plan = []
    vis_cols = ["pink", "white", "yellow"]
    idx = 0
    for r in SUB_R + MID_R + LARGE_R:
        for shape in ("circle", "square"):
            for _ in range(4):
                plan.append((r, vis_cols[idx % 3], shape, False)); idx += 1
    for _ in range(8):
        plan.append((10, "blue", "circle", True))
    placed = []
    for r, colour, shape, control in plan:
        ok = False
        for _ in range(600):
            cx = int(rng.integers(30 + r, w - 30 - r))
            cy = int(rng.integers(30 + r, h - 30 - r))
            if any(math.hypot(cx - o["cx"], cy - o["cy"]) <= o["r"] + r + 20 for o in objects):
                continue
            if any(math.hypot(cx - x, cy - y) <= rr + r + 20 for x, y, rr in placed):
                continue
            ok = True
            break
        if not ok:
            continue
        placed.append((cx, cy, r))
        bgr = COLORS[colour]
        if shape == "circle":
            cv2.circle(out, (cx, cy), r, bgr, -1)
            nominal = math.pi * r * r
        else:
            side = int(round(r * math.sqrt(math.pi)))
            cv2.rectangle(out, (cx - side // 2, cy - side // 2),
                          (cx - side // 2 + side, cy - side // 2 + side), bgr, -1)
            nominal = float(side * side)
        items.append({"cx": cx, "cy": cy, "r": r, "colour": colour, "shape": shape,
                      "control": control, "stratum": stratum(r, control),
                      "nominal_area": round(nominal, 1)})
    return out, items


def draw_native_r6(small_clean, items, s):
    """Draw only the r=6 items natively on the already-downscaled clean scene."""
    out = small_clean.copy()
    for it in items:
        if it["r"] != 6:
            continue
        cx, cy = int(round(it["cx"] * s)), int(round(it["cy"] * s))
        bgr = COLORS[it["colour"]]
        if it["shape"] == "circle":
            cv2.circle(out, (cx, cy), max(1, int(round(6 * s))), bgr, -1)
        else:
            side = max(1, int(round(11 * s)))
            cv2.rectangle(out, (cx - side // 2, cy - side // 2),
                          (cx - side // 2 + side, cy - side // 2 + side), bgr, -1)
    return out


def measure(image, items, s, kernel):
    cnts = contours_of(image, kernel)
    rows = {"square": [], "circle": []}
    for it in items:
        if it["r"] != 6:
            continue
        cx, cy = it["cx"] * s, it["cy"] * s
        raw = None
        for c, ar in cnts:
            if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
                raw = ar
                break
        rows[it["shape"]].append({
            "seed_item": f"{it['cx']},{it['cy']}", "colour": it["colour"],
            "raw": None if raw is None else round(raw, 3),
            "norm": None if raw is None else round(raw / (s * s), 3)})
    return rows


def stats(rows, s):
    vals = [r["norm"] for r in rows if r["norm"] is not None]
    raws = [r["raw"] for r in rows if r["raw"] is not None]
    fl = eff_floor(s)
    if not vals:
        return {"n": len(rows), "found": 0, "missing": len(rows)}
    v = np.array(vals)
    return {"n": len(rows), "found": len(vals), "missing": len(rows) - len(vals),
            "min": round(float(v.min()), 1), "median": round(float(np.median(v)), 1),
            "max": round(float(v.max()), 1),
            "range": round(float(v.max() - v.min()), 1),
            "iqr": round(float(np.percentile(v, 75) - np.percentile(v, 25)), 1),
            "std": round(float(v.std()), 2),
            "above_120": int(sum(1 for x in vals if x >= 120)),
            "at_or_above_floor": int(sum(1 for a in raws if a >= fl)),
            "floor_m0": fl,
            "norms_sorted": sorted(round(x, 1) for x in vals)}


R = {"scales": SCALES, "kernels_scaled": {f"s={s}": odd_kernel(s) for s in SCALES},
     "prereg": "data/2026-12-05-square-tail-factorial-prereg.md", "cells": {}}

bases = []
for seed, nb, nd in ORIG:
    img, objs = load_scene(seed, nb, nd)
    cimg, items = plant_clutter(img, objs, seed)
    bases.append((seed, img, cimg, items))
    log({"stage": "planted", "seed": seed, "items": len(items),
         "r6": sum(1 for i in items if i["r"] == 6)})

for s in SCALES:
    w, h = int(round(1280 * s)), int(round(960 * s))
    ks = odd_kernel(s)
    cell = {}
    # resampled images (plant then resize) and native images (resize clean, draw r6)
    res_imgs, nat_imgs = [], []
    all_items = []
    for seed, img, cimg, items in bases:
        res_imgs.append(cv2.resize(cimg, (w, h), interpolation=cv2.INTER_AREA))
        small_clean = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        nat_imgs.append(draw_native_r6(small_clean, items, s))
        all_items.append(items)
    arms = {"A_resamp_scaled": (res_imgs, ks), "B_resamp_fixed7": (res_imgs, 7),
            "C_native_scaled": (nat_imgs, ks), "D_native_fixed7": (nat_imgs, 7)}
    for arm, (imgs, kern) in arms.items():
        sq, ci = [], []
        for im, items in zip(imgs, all_items):
            rows = measure(im, items, s, kern)
            sq.extend(rows["square"]); ci.extend(rows["circle"])
        cell[arm] = {"kernel": kern, "square": stats(sq, s), "circle": stats(ci, s),
                     "square_rows": sq, "circle_rows": ci}
        log({"stage": "cell", "s": s, "arm": arm, "kernel": kern,
             "sq_range": cell[arm]["square"].get("range"), "sq_max": cell[arm]["square"].get("max"),
             "sq_missing": cell[arm]["square"]["missing"]})
    R["cells"][f"s={s}"] = cell
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, ensure_ascii=False)

log({"stage": "DONE", "out": OUT})
