"""Fragmentation onset + CC-count guard bench (2026-11-28).
Prereg: 2026-11-28-fragmentation-guard-prereg.md
Memory-light: one scene image at a time; only area lists retained.
Estimator code identical to 2026-11-13 bench (RAW = CC pixel areas).
"""
import json, math, os, sys, time, gc
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
OUT = os.path.join(BASE, "2026-11-28-fragmentation-guard-bench.json")
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_frag_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

SCALES = [1.0, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.5]
REFS_OLD = {"m7": 3806.0, "raw": 3718.5}
POOLS = {
    "W1": [(11111, 34, 20), (11212, 30, 17), (11313, 37, 21), (11414, 32, 18)],
    "W2": [(12111, 35, 19), (12212, 31, 18), (12313, 36, 20), (12414, 33, 19)],
}

def areas_all(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    out = {}
    n_cc, _labels, stats, _cents = cv2.connectedComponentsWithStats(mask, 8)
    out["raw"] = [float(stats[i][4]) for i in range(1, n_cc)]
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, kernel)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out["m7"] = [float(cv2.contourArea(c)) for c in cs]
    return out

def blind_upper(areas):
    a = np.array(sorted(x for x in areas if x > 0), dtype=float)
    if len(a) < 8:
        return None, int(len(a)), 0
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
        return None, int(len(a)), 0
    return round(float(np.median(hi)), 1), int(len(a)), int(len(hi))

def shat(um, ref):
    return round(math.sqrt(um / ref), 4) if (um and ref) else None

def err(sh, s):
    return round(sh / s - 1.0, 4) if sh else None

R = {"prereg": "data/2026-11-28-fragmentation-guard-prereg.md", "scales": SCALES,
     "refs_old": REFS_OLD, "pools": {}}
t0 = time.time()
for pool_name, scenes in POOLS.items():
    scene_recs = []
    pooled = {}  # s -> {"raw": [...], "m7": [...]}
    truth_tot = {"blooms": 0, "buds": 0}
    for seed, nb, nd in scenes:
        p = os.path.join(WORK, f"{pool_name}_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        img = cv2.imread(p)
        per_s = {}
        for s in SCALES:
            w = int(round(1280 * s)); h = int(round(960 * s))
            small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            aa = areas_all(small)
            del small
            um_raw, n_raw, _ = blind_upper(aa["raw"])
            um_m7, n_m7, n_up_m7 = blind_upper(aa["m7"])
            sh_raw = shat(um_raw, REFS_OLD["raw"])
            per_s[str(s)] = {
                "n_raw_cc": n_raw, "n_m7_contours": n_m7, "n_m7_upper": n_up_m7,
                "um_raw": um_raw, "um_m7": um_m7,
                "shat_raw": sh_raw, "err_raw": err(sh_raw, s),
                "shat_m7": shat(um_m7, REFS_OLD["m7"]),
                "err_m7": err(shat(um_m7, REFS_OLD["m7"]), s),
                "r_truth": round(n_raw / truth["blooms"], 4) if truth["blooms"] else None,
                "r_proxy": round(n_raw / n_up_m7, 4) if n_up_m7 else None,
            }
            pooled.setdefault(str(s), {"raw": [], "m7": []})
            pooled[str(s)]["raw"].extend(aa["raw"])
            pooled[str(s)]["m7"].extend(aa["m7"])
        scene_recs.append({"seed": seed, "nominal": [nb, nd],
                           "actual_blooms": truth["blooms"], "actual_buds": truth["buds"],
                           "per_scale": per_s})
        truth_tot["blooms"] += truth["blooms"]; truth_tot["buds"] += truth["buds"]
        del img; gc.collect()
        print(f"[{pool_name}] scene {seed} done actual={truth['blooms']}+{truth['buds']}", flush=True)
    pool_pts = []
    for s in SCALES:
        um_raw, n_raw, _ = blind_upper(pooled[str(s)]["raw"])
        um_m7, n_m7, n_up_m7 = blind_upper(pooled[str(s)]["m7"])
        sh_raw = shat(um_raw, REFS_OLD["raw"])
        pool_pts.append({"s": s, "n_raw_cc": n_raw, "n_m7_upper": n_up_m7,
                         "um_raw": um_raw, "shat_raw": sh_raw, "err_raw": err(sh_raw, s),
                         "shat_m7": shat(um_m7, REFS_OLD["m7"]),
                         "err_m7": err(shat(um_m7, REFS_OLD["m7"]), s),
                         "r_truth": round(n_raw / truth_tot["blooms"], 4),
                         "r_proxy": round(n_raw / n_up_m7, 4) if n_up_m7 else None})
    R["pools"][pool_name] = {"truth_totals": truth_tot, "scenes": scene_recs, "pooled": pool_pts}
    print(f"[{pool_name}] pooled done", flush=True)

R["elapsed_s"] = round(time.time() - t0, 1)
with open(OUT, "w") as f:
    json.dump(R, f, indent=1)
print("WROTE", OUT, "elapsed", R["elapsed_s"], flush=True)
