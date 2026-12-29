"""Counterfactual matching arms (2026-12-28, posthoc): at the platform
floor of each deep scale, recompute subfloor leak counts under
  A  verbatim bench matching (tol = max(18s, 1.2*r*s + 6), items in
     planting order)
  B  tolerance without the unscaled +6 constant
     (tol = max(18s, 1.2*r*s))
  C  verbatim tolerance, greedy order reversed by descending radius
  D  B + C combined
Question: do the platform-floor leak events survive a change in the
scoring geometry alone (detector untouched)?"""
import json, math, os, sys
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_deepdown_bench"
os.makedirs(WORK, exist_ok=True)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

src = open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-28-fragment-attribution-bench.py").read()
exec(src.split("orig_bases = []")[0].split("def contour_diag")[0].replace(
    'OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-28-fragment-attribution-bench.json"', 'OUT = "/tmp/x.json"'))


def fp_dets_of(dets, objects, s):
    used = set(); det_used = set()
    for di, d in enumerate(dets):
        best, bd = None, 1e9
        for i, o in enumerate(objects):
            if i in used or o["label"] != d.label:
                continue
            dist = math.hypot(d.cx - o["cx"], d.cy - o["cy"])
            if dist < bd:
                bd, best = dist, i
        if best is not None and bd <= max(38.0 * s, objects[best]["r"] * s * 1.1):
            used.add(best); det_used.add(di)
    return [d for i, d in enumerate(dets) if i not in det_used]


def count_leaks(fp_dets, items, s, tol_mode, order_mode):
    order = list(range(len(items)))
    if order_mode == "desc_r":
        order.sort(key=lambda i: -items[i]["r"])
    taken = set(); passed_ids = []
    for i in order:
        it = items[i]
        cx, cy = it["cx"] * s, it["cy"] * s
        if tol_mode == "verbatim":
            tol = max(18.0 * s, 1.2 * it["r"] * s + 6)
        else:
            tol = max(18.0 * s, 1.2 * it["r"] * s)
        best, bd = None, 1e9
        for j, d in enumerate(fp_dets):
            if j in taken:
                continue
            dist = math.hypot(d.cx - cx, d.cy - cy)
            if dist < bd:
                bd, best = dist, j
        if best is not None and bd <= tol:
            taken.add(best); passed_ids.append(i)
    sub = [items[i] for i in passed_ids if items[i]["stratum"] == "subfloor"]
    return {"true_sub": sum(1 for it in sub if it["nominal_area"] < 120),
            "radius_sub": len(sub),
            "ids": [f"{it['seed']}#{it['idx']}" for it in sub]}


orig_bases = []
for seed, nb, nd in ORIG:
    img, objs = load_scene(seed, nb, nd)
    orig_bases.append((seed, img, objs))
cluttered = []
for seed, img, objs in orig_bases:
    cimg, items = plant_clutter(img, objs, seed)
    cluttered.append((seed, cimg, objs, items))

PLAT = {0.18: 4, 0.17: 3, 0.16: 3, 0.15: 3}
PLAT_M = {0.18: 0.0, 0.17: 0.0, 0.16: 0.0, 0.15: 0.0}
results = {}
for s in SCALES:
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern = odd_kernel(s)
    bloom_min = max(1, int(round(BASE_BLOOM * s * s)))
    floor = eff_floor(s, PLAT_M[s])
    assert floor == PLAT[s], (s, floor)
    arms = {a: {"true_sub": 0, "radius_sub": 0, "ids": []} for a in "ABCD"}
    for seed, im, objs, items in cluttered:
        small = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        sobjs = [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs]
        dets = detect_with(small, floor, bloom_min, kern)
        fp = fp_dets_of(dets, sobjs, s)
        for arm, tm, om in (("A", "verbatim", "plant"), ("B", "noslack", "plant"),
                            ("C", "verbatim", "desc_r"), ("D", "noslack", "desc_r")):
            r = count_leaks(fp, items, s, tm, om)
            arms[arm]["true_sub"] += r["true_sub"]; arms[arm]["radius_sub"] += r["radius_sub"]
            arms[arm]["ids"] += r["ids"]
    results[f"s={s}"] = {"floor": floor, "arms": arms}
    print(json.dumps({"s": s, "floor": floor, "arms": arms}, ensure_ascii=False))

json.dump(results, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-28-fragment-attribution-counterfactual.json", "w"),
          ensure_ascii=False, indent=2)
print("DONE")
