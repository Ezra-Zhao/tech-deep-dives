"""Pool-difference decomposition bench (2026-12-13). Prereg frozen.
Only s=0.5 calibration scale; retains per-scene area lists for the
C(8,4)=70 recombination experiment and generator truth radii."""
import json, math, os, sys, time, gc, itertools
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
OUT = os.path.join(BASE, "2026-12-13-pooldiff-decomp-bench.json")
sys.path.insert(0, REPO); os.chdir(REPO)
WORK = "/tmp/bloom_pooldiff_bench"; os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

CAL_S = 0.5
POOLS = {
    "X1": [(21111, 34, 20), (21212, 30, 17), (21313, 37, 21), (21414, 32, 18)],
    "X2": [(22111, 35, 19), (22212, 31, 18), (22313, 36, 20), (22414, 33, 19)],
}
KEYS = ("m7", "m3", "raw")

def areas_all(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    out = {}
    n_cc, _l, stats, _c = cv2.connectedComponentsWithStats(mask, 8)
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
    if len(a) < 8: return None, int(len(a))
    la = np.log(a); c = np.array([np.percentile(la, 25), np.percentile(la, 75)]); lab = None
    for _ in range(100):
        lab = np.argmin(np.abs(la[:, None] - c[None, :]), axis=1)
        nc = np.array([la[lab == k].mean() if np.any(lab == k) else c[k] for k in range(2)])
        if np.allclose(nc, c): break
        c = nc
    hi = a[lab == 1]
    return (round(float(np.median(hi)), 1), int(len(a))) if len(hi) else (None, int(len(a)))

def ref_of(areas):
    um, n = blind_upper(areas)
    return (round(um / CAL_S**2, 1) if um else None), n

R = {"prereg": "data/2026-12-13-pooldiff-decomp-prereg.md", "cal_scale": CAL_S, "pools": {}}
t0 = time.time()
scene_areas = {}  # (pool, seed) -> {key: [areas]}
for pool_name, scenes in POOLS.items():
    srecs = []
    for seed, nb, nd in scenes:
        p = os.path.join(WORK, f"{pool_name}_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        img = cv2.imread(p)
        w = int(round(1280 * CAL_S)); h = int(round(960 * CAL_S))
        small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        aa = areas_all(small)
        scene_areas[(pool_name, seed)] = aa
        radii = [o["r"] for o in truth["objects"] if o["label"] == "bloom"]
        bud_r = [o["r"] for o in truth["objects"] if o["label"] == "bud"]
        per = {}
        for key in KEYS:
            r_, n_ = ref_of(aa[key]); per[key] = {"ref": r_, "n": n_}
        srecs.append({"seed": seed, "actual_blooms": truth["blooms"], "actual_buds": truth["buds"],
                      "bloom_radii": radii, "bud_radii": bud_r, "per_scene_ref": per})
        del img, small; gc.collect()
        print(f"[{pool_name}] {seed} done", flush=True)
    pooled_ref = {}
    for key in KEYS:
        r_, n_ = ref_of([a for sd in srecs for a in scene_areas[(pool_name, sd["seed"])][key]])
        pooled_ref[key] = {"ref": r_, "n": n_}
    all_r = [r for sd in srecs for r in sd["bloom_radii"]]
    R["pools"][pool_name] = {"scenes": srecs, "pooled_ref": pooled_ref,
        "truth": {"n_blooms": len(all_r), "median_r": float(np.median(all_r)),
                  "mean_r": round(float(np.mean(all_r)), 3),
                  "median_r2": float(np.median(np.array(all_r, dtype=float)**2)),
                  "mean_r2": round(float(np.mean(np.array(all_r, dtype=float)**2)), 2)}}
    print(f"[{pool_name}] pooled_ref={pooled_ref} truth={R['pools'][pool_name]['truth']}", flush=True)

# recombination: all C(8,4) combos of scenes
all_scenes = [(pn, sd["seed"]) for pn in POOLS for sd in R["pools"][pn]["scenes"]]
combos = []
for combo in itertools.combinations(all_scenes, 4):
    k = sum(1 for pn, _ in combo if pn == "X2")
    rec = {"k_x2": k, "scenes": [f"{pn}:{sd}" for pn, sd in combo]}
    for key in KEYS:
        r_, _n = ref_of([a for sc in combo for a in scene_areas[sc][key]])
        rec[f"ref_{key}"] = r_
    combos.append(rec)
R["recombination"] = combos
R["elapsed_sec"] = round(time.time() - t0, 1)
with open(OUT, "w") as f: json.dump(R, f, indent=2, ensure_ascii=False)
print("DONE", OUT, R["elapsed_sec"])
