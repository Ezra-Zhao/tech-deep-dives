"""Focused diagnostic: source of the borrowed detections credited to the
two platform-floor 'leak' individuals (101#7 at s=0.15/0.16/0.17 and
202#30 at s=0.17). For each case: dump the matched FP detection, its
distance to the nearest GT object and nearest other clutter item, and
whether the item's own centre pixel is present in the petal mask before
and after morphology."""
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

exec(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-28-fragment-attribution-bench.py").read().split("orig_bases = []")[0].split("def contour_diag")[0].replace('OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-28-fragment-attribution-bench.json"', 'OUT = "/tmp/x.json"'))

CASES = [(101, 7, [0.15, 0.16, 0.17]), (202, 30, [0.17])]
out = []
for seed, nb, nd in ORIG:
    img, objs = load_scene(seed, nb, nd)
    cimg, items = plant_clutter(img, objs, seed)
    for cseed, cidx, scales in CASES:
        if cseed != seed:
            continue
        it = items[cidx]
        for s in scales:
            w, h = int(round(1280 * s)), int(round(960 * s))
            small = cv2.resize(cimg, (w, h), interpolation=cv2.INTER_AREA)
            sobjs = [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs]
            kern = odd_kernel(s)
            bloom_min = max(1, int(round(BASE_BLOOM * s * s)))
            floor = eff_floor(s, 0.0)
            dets = detect_with(small, floor, bloom_min, kern)
            # replicate GT matching to get fp_dets
            used = set(); det_used = set()
            for di, d in enumerate(dets):
                best, bd = None, 1e9
                for i, o in enumerate(sobjs):
                    if i in used or o["label"] != d.label:
                        continue
                    dist = math.hypot(d.cx - o["cx"], d.cy - o["cy"])
                    if dist < bd:
                        bd, best = dist, i
                if best is not None and bd <= max(38.0 * s, sobjs[best]["r"] * s * 1.1):
                    used.add(best); det_used.add(di)
            fp_dets = [d for i, d in enumerate(dets) if i not in det_used]
            cx, cy = it["cx"] * s, it["cy"] * s
            tol = max(18.0 * s, 1.2 * it["r"] * s + 6)
            cand = [(math.hypot(d.cx - cx, d.cy - cy), d) for d in fp_dets]
            cand.sort(key=lambda t: t[0])
            dist, d = cand[0]
            # nearest GT to the borrowed detection centre
            gt_near = min(sobjs, key=lambda o: math.hypot(d.cx - o["cx"], d.cy - o["cy"]))
            gt_dist = math.hypot(d.cx - gt_near["cx"], d.cy - gt_near["cy"])
            cl_near = min((o for o in items if o["idx"] != cidx),
                          key=lambda o: math.hypot(d.cx - o["cx"] * s, d.cy - o["cy"] * s))
            cl_dist = math.hypot(d.cx - cl_near["cx"] * s, d.cy - cl_near["cy"] * s)
            # own-centre mask presence pre/post morphology
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            m0 = ColorSegmentationDetector._petal_mask(hsv)
            ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kern, kern))
            m1 = cv2.morphologyEx(cv2.morphologyEx(m0, cv2.MORPH_CLOSE, ker), cv2.MORPH_OPEN, ker)
            px, py = int(round(cx)), int(round(cy))
            own_pre = int(m0[py, px]) if 0 <= py < h and 0 <= px < w else None
            own_post = int(m1[py, px]) if 0 <= py < h and 0 <= px < w else None
            # any mask pixel within the item's scaled footprint (radius max(1, r*s))
            rr = max(1.0, it["r"] * s)
            ys, xs = np.nonzero(m1[max(0, py-3):py+4, max(0, px-3):px+4])
            near_post = int(len(xs))
            rec = {"seed": seed, "idx": cidx, "s": s, "floor": floor, "kernel": kern,
                   "item": {k: it[k] for k in ("r", "shape", "colour", "nominal_area", "cx", "cy")},
                   "tol_px": round(tol, 2), "det_dist_px": round(dist, 2), "hit": bool(dist <= tol),
                   "det": {"label": d.label, "cx": round(d.cx, 1), "cy": round(d.cy, 1), "w": d.w, "h": d.h},
                   "det_to_nearest_gt_px": round(gt_dist, 2),
                   "nearest_gt": {"label": gt_near["label"], "r_scaled": round(gt_near["r"], 1)},
                   "det_to_nearest_other_clutter_px": round(cl_dist, 2),
                   "nearest_other_clutter": {"idx": cl_near["idx"], "r": cl_near["r"], "shape": cl_near["shape"]},
                   "own_centre_mask_pre": own_pre, "own_centre_mask_post": own_post,
                   "mask_px_7x7_post": near_post}
            out.append(rec)
            print(json.dumps(rec, ensure_ascii=False))
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-28-fragment-attribution-diag.json", "w"), ensure_ascii=False, indent=2)
print("DONE")
