"""Supplementary band census: contours with raw area in [lo, hi) flip between arms.
The bench census used area == lo, which misses half-integer areas (e.g. 5.5 at s=0.22).
This recomputes the flip band properly on the same bench images."""
import importlib.util, json, math, os, sys
import numpy as np
import cv2

spec = importlib.util.spec_from_file_location("bench", "2026-12-06-floor-rounding-bench.py")
# Do not execute bench main; instead copy the needed helpers by exec of the file up to the R block.
src = open("2026-12-06-floor-rounding-bench.py").read()
head = src[:src.index('R = {')]
g = {}
exec(head, g)

REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO)
os.chdir(REPO)
from simulator.generate import generate_image

WORK = "/tmp/bloom_floorround_bench"
orig = []
for seed, nb, nd in g["ORIG"]:
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    orig.append((seed, cv2.imread(p), truth["objects"]))

out = {}
for s in g["SCALES"]:
    floors = {m: g["floor_mode"](s, m) for m in g["MODES"]}
    lo, hi = min(floors.values()), max(floors.values())
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern = g["odd_kernel"](s)
    band_clut = band_clut_bud = tot_clut = 0
    band_clean_bud = found_clean_bud = 0
    band_clean_all = 0
    for seed, img, objs in orig:
        cimg, items = g["plant_clutter"](img, objs, seed)
        small = cv2.resize(cimg, (w, h), interpolation=cv2.INTER_AREA)
        cnts = g["contours_of"](small, kern)
        tot_clut += len(cnts)
        bud_pts = [(o["cx"] * s, o["cy"] * s) for o in objs if o["label"] == "bud"]
        for c, ar in cnts:
            if lo <= ar < hi:
                band_clut += 1
                if any(cv2.pointPolygonTest(c, (float(x), float(y)), False) >= 0 for x, y in bud_pts):
                    band_clut_bud += 1
        smallc = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        cntsc = g["contours_of"](smallc, kern)
        band_clean_all += sum(1 for _, ar in cntsc if lo <= ar < hi)
        for o in objs:
            if o["label"] != "bud":
                continue
            for c, ar in cntsc:
                if cv2.pointPolygonTest(c, (float(o["cx"] * s), float(o["cy"] * s)), False) >= 0:
                    found_clean_bud += 1
                    if lo <= ar < hi:
                        band_clean_bud += 1
                    break
    out[f"s={s}"] = {"lo": lo, "hi": hi, "cluttered_band": band_clut,
                     "cluttered_band_with_bud": band_clut_bud, "cluttered_total": tot_clut,
                     "clean_band_all": band_clean_all, "clean_bud_band": band_clean_bud,
                     "clean_bud_found": found_clean_bud}
    print(json.dumps({"s": s, **out[f"s={s}"]}), flush=True)
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-06-floor-rounding-census2.json", "w"), indent=2)
print("DONE")
