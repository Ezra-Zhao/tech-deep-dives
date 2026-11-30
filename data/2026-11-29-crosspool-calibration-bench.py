"""Cross-pool calibration transfer bench (2026-11-29).
Prereg: 2026-11-29-crosspool-calibration-prereg.md
Memory-light: one scene image at a time; only area lists retained.
Estimator code identical to 2026-11-13 bench (RAW = CC pixel areas).
"""
import json, math, os, sys, time, gc
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
OUT = os.path.join(BASE, "2026-11-29-crosspool-calibration-bench.json")
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_crosspool_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

SCALES = [1.0, 0.8, 0.65, 0.5, 0.4, 0.35, 0.30, 0.28, 0.25, 0.22, 0.18, 0.15, 0.12, 0.10, 0.07]
REFS_OLD = {"m7": 3806.0, "m3": 3740.0, "raw": 3718.5}
CAL_S = 0.5
POOLS = {
    "X1": [(21111, 34, 20), (21212, 30, 17), (21313, 37, 21), (21414, 32, 18)],
    "X2": [(22111, 35, 19), (22212, 31, 18), (22313, 36, 20), (22414, 33, 19)],
}

def areas_all(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    out = {}
    n_cc, _labels, stats, _cents = cv2.connectedComponentsWithStats(mask, 8)
    out["raw"] = [float(stats[i][4]) for i in range(1, n_cc)]
    for k in (7, 3):
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel)
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        out[f"m{k}"] = [float(cv2.contourArea(c)) for c in cs]
    return out

def blind_upper(areas):
    a = np.array(sorted(x for x in areas if x > 0), dtype=float)
    if len(a) < 8:
        return None, int(len(a))
    la = np.log(a)
    c = np.array([np.percentile(la, 25), np.percentile(la, 75)])
    lab = None
    for _ in range(100):
        lab = np.argmin(np.abs(la[:, None] - c[None, :]), axis=1)
        nc = np.array([la[lab == k].mean() if np.any(lab == k) else c[k] for k in range(2)])
        if np.allclose(nc, c):
            break
        c = nc
    hi = a[lab == 1]
    if len(hi) == 0:
        return None, int(len(a))
    return round(float(np.median(hi)), 1), int(len(a))

def shat(um, ref):
    return round(math.sqrt(um / ref), 4) if (um and ref) else None

def err(sh, s):
    return round(sh / s - 1.0, 4) if sh else None

R = {"prereg": "data/2026-11-29-crosspool-calibration-prereg.md", "scales": SCALES,
     "refs_old": REFS_OLD, "cal_scale": CAL_S, "pools": {}}
t0 = time.time()
for pool_name, scenes in POOLS.items():
    scene_data = []
    for seed, nb, nd in scenes:
        p = os.path.join(WORK, f"{pool_name}_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        img = cv2.imread(p)
        by_scale = {}
        for s in SCALES:
            w = int(round(1280 * s)); h = int(round(960 * s))
            small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            by_scale[str(s)] = areas_all(small)
            del small
        scene_data.append({"seed": seed, "nominal": [nb, nd],
                           "actual_blooms": truth["blooms"], "actual_buds": truth["buds"],
                           "by_scale": by_scale})
        del img; gc.collect()
        print(f"[{pool_name}] scene {seed} done actual={truth['blooms']}+{truth['buds']}", flush=True)
    # FULL refs per estimator from pooled s=0.5
    refs_new = {}
    for key in ("m7", "m3", "raw"):
        pooled = [a for sd in scene_data for a in sd["by_scale"][str(CAL_S)][key]]
        um, n = blind_upper(pooled)
        refs_new[key] = {"ref": round(um / (CAL_S ** 2), 1) if um else None,
                         "cal_upper_median": um, "n_cal_areas": n}
    pooled_points = []
    for s in SCALES:
        rec = {"s": s}
        ums = {}
        for key in ("m7", "m3", "raw"):
            pooled = [a for sd in scene_data for a in sd["by_scale"][str(s)][key]]
            um, ntot = blind_upper(pooled)
            ums[key] = um
            rec[f"upper_med_{key}"] = um; rec[f"n_{key}"] = ntot
            rec[f"sh_old_{key}"] = shat(um, REFS_OLD[key]); rec[f"err_old_{key}"] = err(rec[f"sh_old_{key}"], s)
            rec[f"sh_new_{key}"] = shat(um, refs_new[key]["ref"]); rec[f"err_new_{key}"] = err(rec[f"sh_new_{key}"], s)
        for tag in ("old", "new"):
            vals = [rec[f"sh_{tag}_{k}"] for k in ("m7", "m3", "raw")]
            med = round(float(np.median(vals)), 4) if all(v is not None for v in vals) else None
            rec[f"sh_med3_{tag}"] = med; rec[f"err_med3_{tag}"] = err(med, s)
            # which estimator is the median
            rec[f"med3_identity_{tag}"] = ["m7", "m3", "raw"][int(np.argsort(vals)[1])] if all(v is not None for v in vals) else None
        rec["div_old"] = round(rec["sh_old_m7"] / rec["sh_old_m3"] - 1.0, 4) if (rec["sh_old_m7"] and rec["sh_old_m3"]) else None
        rec["div_new"] = round(rec["sh_new_m7"] / rec["sh_new_m3"] - 1.0, 4) if (rec["sh_new_m7"] and rec["sh_new_m3"]) else None
        pooled_points.append(rec)
    R["pools"][pool_name] = {"scenes": [{"seed": sd["seed"], "nominal": sd["nominal"],
                                         "actual_blooms": sd["actual_blooms"], "actual_buds": sd["actual_buds"]} for sd in scene_data],
                             "refs_new": refs_new, "pooled_points": pooled_points}
    with open(PROG, "a") as f:
        f.write(json.dumps({"pool": pool_name, "refs_new": refs_new}) + "\n")
    print(f"[{pool_name}] refs_new={json.dumps(refs_new)}", flush=True)
    del scene_data; gc.collect()

R["elapsed_sec"] = round(time.time() - t0, 1)
with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
print("DONE", OUT, R["elapsed_sec"])
