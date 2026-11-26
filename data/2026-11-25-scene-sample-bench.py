"""Scene sample-size vs upper-cluster median error bench (2026-11-25).
Prereg: 2026-11-25-scene-sample-prereg.md
Memory-light: one scene image at a time; only contour-area lists are retained.
Estimator code identical to 2026-11-12 / 2026-11-24 benches, plus recording
of upper-cluster size and upper median (new record fields only).
"""
import json, math, os, sys, time, gc
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
OUT = os.path.join(BASE, "2026-11-25-scene-sample-bench.json")
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_scene_sample_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

SCALES = [1.0, 0.8, 0.65, 0.5, 0.4, 0.35, 0.30, 0.28, 0.25, 0.22, 0.18, 0.15, 0.12, 0.10, 0.07]
REF7, REF3 = 3806.0, 3740.0
LEVELS = {
    "L1": [(6211 + i, 6, 3) for i in range(8)],
    "L2": [(6221 + i, 9, 5) for i in range(8)],
    "L3": [(6231 + i, 13, 7) for i in range(8)],
    "L4": [(6241 + i, 19, 11) for i in range(8)],
    "L5": [(6251 + i, 28, 16) for i in range(8)],
    "L6": [(6261 + i, 40, 22) for i in range(8)],
    "L7": [(6271 + i, 56, 31) for i in range(8)],
}

def morph_areas(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel)
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [float(cv2.contourArea(c)) for c in contours]

def blind_cluster(areas):
    a = np.array(sorted(x for x in areas if x > 0), dtype=float)
    if len(a) < 8:
        return None
    la = np.log(a)
    c = np.array([np.percentile(la, 25), np.percentile(la, 75)])
    lab = None
    for _ in range(100):
        lab = np.argmin(np.abs(la[:, None] - c[None, :]), axis=1)
        nc = np.array([la[lab == k].mean() if np.any(lab == k) else c[k] for k in range(2)])
        if np.allclose(nc, c):
            break
        c = nc
    lo = a[lab == 0]; hi = a[lab == 1]
    if len(lo) == 0 or len(hi) == 0:
        return None
    return {"upper_median": round(float(np.median(hi)), 1), "n_total": int(len(a)),
            "n_upper": int(len(hi)), "n_lower": int(len(lo))}

def est_full(areas, ref, s):
    cl = blind_cluster(areas)
    if cl is None:
        return None
    sh = round(math.sqrt(cl["upper_median"] / ref), 4)
    return {"s_hat": sh, "err": round(sh / s - 1.0, 4),
            "upper_median": cl["upper_median"], "n_total": cl["n_total"],
            "n_upper": cl["n_upper"],
            "med_err": round(cl["upper_median"] / (ref * s * s) - 1.0, 4)}

def tier(div):
    if div is None:
        return "NOEST"
    a = abs(div)
    return "GREEN" if a <= 0.02 else ("AMBER" if a <= 0.15 else "RED")

R = {"prereg": "data/2026-11-25-scene-sample-prereg.md", "scales": SCALES,
     "refs": {"REF7": REF7, "REF3": REF3}, "levels": {}}
t0 = time.time()
all_scene_points = []
for level, scenes in LEVELS.items():
    level_rec = {"scenes": [], "scene_points": []}
    for seed, nb, nd in scenes:
        p = os.path.join(WORK, f"{level}_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        img = cv2.imread(p)
        scene_meta = {"seed": seed, "level": level, "nominal": [nb, nd],
                      "actual_blooms": truth["blooms"], "actual_buds": truth["buds"]}
        level_rec["scenes"].append(scene_meta)
        for s in SCALES:
            w = int(round(1280 * s)); h = int(round(960 * s))
            small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            e7 = est_full(morph_areas(small, 7), REF7, s)
            e3 = est_full(morph_areas(small, 3), REF3, s)
            del small
            div = round(e7["s_hat"] / e3["s_hat"] - 1.0, 4) if (e7 and e3) else None
            pt = {"seed": seed, "level": level, "s": s,
                  "actual_blooms": truth["blooms"], "actual_buds": truth["buds"],
                  "s_hat7": e7["s_hat"] if e7 else None, "err7": e7["err"] if e7 else None,
                  "n_up7": e7["n_upper"] if e7 else None, "n_tot7": e7["n_total"] if e7 else None,
                  "upper_med7": e7["upper_median"] if e7 else None, "med_err7": e7["med_err"] if e7 else None,
                  "s_hat3": e3["s_hat"] if e3 else None, "err3": e3["err"] if e3 else None,
                  "n_up3": e3["n_upper"] if e3 else None, "n_tot3": e3["n_total"] if e3 else None,
                  "upper_med3": e3["upper_median"] if e3 else None, "med_err3": e3["med_err"] if e3 else None,
                  "div": div, "tier": tier(div),
                  "bad": bool(e7 is not None and abs(e7["err"]) > 0.10),
                  "noest": e7 is None}
            level_rec["scene_points"].append(pt)
            all_scene_points.append(pt)
        del img
        gc.collect()
        print(f"[{level}] scene {seed} done actual={truth['blooms']}+{truth['buds']}", flush=True)
    R["levels"][level] = level_rec
    with open(PROG, "a") as f:
        est = [pt for pt in level_rec["scene_points"] if not pt["noest"]]
        f.write(json.dumps({"level": level, "n_points": len(level_rec["scene_points"]),
                            "n_est": len(est),
                            "n_bad": sum(1 for pt in est if pt["bad"])}) + "\n")
    print(f"[{level}] done", flush=True)

R["n_scene_points"] = len(all_scene_points)
R["elapsed_sec"] = round(time.time() - t0, 1)
with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
print("DONE", OUT, R["elapsed_sec"], "points", len(all_scene_points))
