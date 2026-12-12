"""RAW fragmentation transition-band bench (2026-12-11).
Prereg: 2026-12-11-raw-fragmentation-band-prereg.md
Estimator code identical to 2026-11-26 bench (RAW = CC pixel areas).
"""
import json, math, os, sys, time, gc
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
OUT = os.path.join(BASE, "2026-12-11-raw-fragmentation-band-bench.json")
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_rawfrag_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

SCALES = [1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.50]
REF_RAW = 3718.5
SCENES = {
    "A": [(21111, 34, 20), (22112, 30, 17), (23113, 37, 21), (24114, 32, 18)],
    "B": [(25115, 35, 19), (26116, 31, 18), (27117, 36, 20), (28118, 33, 19)],
}

def raw_areas(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    n_cc, _l, stats, _c = cv2.connectedComponentsWithStats(mask, 8)
    return [float(stats[i][4]) for i in range(1, n_cc)]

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

R = {"prereg": "data/2026-12-11-raw-fragmentation-band-prereg.md",
     "scales": SCALES, "ref_raw": REF_RAW, "scenes": [], "pooled": []}
t0 = time.time()
all_scene_scale = {}  # seed -> {s: pooled inputs}
pooled_areas = {str(s): [] for s in SCALES}
for pool, scenes in SCENES.items():
    for seed, nb, nd in scenes:
        p = os.path.join(WORK, f"{pool}_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        gt = json.load(open(os.path.splitext(p)[0] + "_groundtruth.json"))
        radii = [o["r"] for o in gt["objects"] if o["label"] == "bloom"]
        img = cv2.imread(p)
        per = {}
        for s in SCALES:
            w = int(round(1280 * s)); h = int(round(960 * s))
            small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
            areas = raw_areas(small)
            pooled_areas[str(s)].extend(areas)
            um, ntot, nhi = blind_upper(areas)
            sh = round(math.sqrt(um / REF_RAW), 4) if um else None
            per[str(s)] = {"upper_med": um, "n_raw": ntot, "n_upper": nhi,
                           "shat": sh, "err": round(sh / s - 1.0, 4) if sh else None,
                           "frag_ratio": round(ntot / max(1, truth["blooms"] + truth["buds"]), 4)}
            del small
        R["scenes"].append({"pool": pool, "seed": seed, "nominal": [nb, nd],
                            "actual_blooms": truth["blooms"], "actual_buds": truth["buds"],
                            "bloom_radius_mean": round(float(np.mean(radii)), 2) if radii else None,
                            "bloom_radius_std": round(float(np.std(radii)), 2) if radii else None,
                            "share_r_ge42": round(float(np.mean([r >= 42 for r in radii])), 4) if radii else None,
                            "per_scale": per})
        del img; gc.collect()
        print(f"[{pool}] scene {seed} done actual={truth['blooms']}+{truth['buds']}", flush=True)

for s in SCALES:
    areas = pooled_areas[str(s)]
    um, ntot, nhi = blind_upper(areas)
    sh = round(math.sqrt(um / REF_RAW), 4) if um else None
    ntruth = sum(sc["actual_blooms"] + sc["actual_buds"] for sc in R["scenes"])
    R["pooled"].append({"s": s, "upper_med": um, "n_raw": ntot, "n_upper": nhi,
                        "shat": sh, "err": round(sh / s - 1.0, 4) if sh else None,
                        "frag_ratio": round(ntot / ntruth, 4)})
R["elapsed_sec"] = round(time.time() - t0, 1)
with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
print("DONE", OUT, R["elapsed_sec"])
