"""Per-item fragment pass-through attribution bench (2026-12-28).

Re-runs the 2026-12-18 closure-point bench verbatim (same scenes, same
clutter planting plan/rng, same P/A3 route, same scoring) but records,
for every (s, m) cell, exactly WHICH clutter items passed, the detection
they matched, and per-subfloor-item contour diagnostics at m=0.

Design frozen in data/2026-12-28-fragment-attribution-prereg.md.
Usage: .venv/bin/python 2026-12-28-fragment-attribution-bench.py <repo> <out_json>
"""
import json, math, os, sys
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-28-fragment-attribution-bench.json"
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_deepdown_bench"
os.makedirs(WORK, exist_ok=True)

from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
SCALES = [0.18, 0.17, 0.16, 0.15]
MARGINS = [-0.60, -0.40, -0.25, -0.15, -0.07, 0.0, 0.07, 0.15, 0.25, 0.40]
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


def eff_floor(s, m):
    return max(1, int(round(BASE_MIN * s * s * (1 + m))))


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def load_scene(seed, nb, nd):
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    return cv2.imread(p), truth["objects"]


def stratum(r, control=False):
    if control:
        return "control_blue"
    if r in SUB_R:
        return "subfloor"
    if r in MID_R:
        return "mid"
    return "large"


def plant_clutter(img, objects, seed):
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
    # neighbour bookkeeping (original-image coordinates)
    for i, it in enumerate(items):
        it["idx"] = i
        it["seed"] = seed
        d_gt = min(math.hypot(it["cx"] - o["cx"], it["cy"] - o["cy"]) for o in objects)
        d_cl = min((math.hypot(it["cx"] - o["cx"], it["cy"] - o["cy"])
                    for j, o in enumerate(items) if j != i), default=None)
        it["dist_nearest_gt"] = round(d_gt, 1)
        it["dist_nearest_clutter"] = None if d_cl is None else round(d_cl, 1)
        it["edge_margin"] = int(min(it["cx"], it["cy"], 1280 - it["cx"], 960 - it["cy"]))
    return out, items


def detect_with(image, min_area, bloom_min, kernel_size):
    det = ColorSegmentationDetector(min_area=int(min_area),
                                    bloom_area_min=int(bloom_min),
                                    morph_kernel=int(kernel_size))
    return det.detect(image)


def evaluate_items(dets, objects, items, s):
    """Verbatim matching logic of the 2026-12-18 bench evaluate(), extended
    to return the per-item passed flag and the matched detection."""
    used_obj = set(); tp = 0
    per = {"bloom": 0, "bud": 0}
    det_used = set()
    for di, d in enumerate(dets):
        best, bd = None, 1e9
        for i, o in enumerate(objects):
            if i in used_obj or o["label"] != d.label:
                continue
            dist = math.hypot(d.cx - o["cx"], d.cy - o["cy"])
            if dist < bd:
                bd, best = dist, i
        if best is not None and bd <= max(38.0 * s, objects[best]["r"] * s * 1.1):
            used_obj.add(best); det_used.add(di); tp += 1; per[d.label] += 1
    fp_dets = [d for i, d in enumerate(dets) if i not in det_used]
    taken = set(); passed = []
    for it in items:
        cx, cy = it["cx"] * s, it["cy"] * s
        tol = max(18.0 * s, 1.2 * it["r"] * s + 6)
        best, bd = None, 1e9
        for j, d in enumerate(fp_dets):
            if j in taken:
                continue
            dist = math.hypot(d.cx - cx, d.cy - cy)
            if dist < bd:
                bd, best = dist, j
        hit = best is not None and bd <= tol
        rec = None
        if hit:
            taken.add(best)
            d = fp_dets[best]
            rec = {"det_label": d.label, "det_bbox_w": int(d.w), "det_bbox_h": int(d.h),
                   "det_bbox_area_px": int(d.w * d.h),
                   "det_dist": round(float(bd), 2)}
        passed.append((hit, rec))
    fp = len(dets) - tp
    res = {"tp": tp, "fp": fp, "det_total": len(dets),
           "bud_recall": round(per["bud"] / max(1, sum(1 for o in objects if o["label"] == "bud")), 4)}

    def rate(sel):
        sub = [(it, p) for it, (p, _) in zip(items, passed) if sel(it)]
        return {"passed": int(sum(1 for _, p in sub if p)), "total": len(sub)}
    res["pass_true_subfloor"] = rate(lambda it: it["stratum"] == "subfloor" and it["nominal_area"] < 120)
    res["pass_radius_subfloor"] = rate(lambda it: it["stratum"] == "subfloor")
    return res, passed


def contours_of(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts]


def contour_diag(image, items, s):
    """For each subfloor item: post-morphology contour area of the contour
    holding its scaled centre (m=0 route), raw pixels and normalised."""
    cnts = contours_of(image, odd_kernel(s))
    out = {}
    for it in items:
        if it["stratum"] != "subfloor":
            continue
        cx, cy = it["cx"] * s, it["cy"] * s
        a = None
        for c, ar in cnts:
            if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
                a = ar
                break
        out[str(it["idx"])] = {"area_px": None if a is None else round(a, 1),
                               "area_norm": None if a is None else round(a / (s * s), 1)}
    return out


orig_bases = []
for seed, nb, nd in ORIG:
    img, objs = load_scene(seed, nb, nd)
    orig_bases.append((seed, img, objs))

cluttered = []
plant_report = {}
for seed, img, objs in orig_bases:
    cimg, items = plant_clutter(img, objs, seed)
    cluttered.append((seed, cimg, objs, items))
    plant_report[str(seed)] = len(items)
log({"stage": "planted", "report": plant_report})

R = {"base_params": {"min_area": BASE_MIN, "bloom_area_min": BASE_BLOOM, "morph_kernel": BASE_KERNEL},
     "scales": SCALES, "margins": MARGINS,
     "kernels": {f"s={s}": odd_kernel(s) for s in SCALES},
     "eff_floors": {f"s={s}": {f"m={m}": eff_floor(s, m) for m in MARGINS} for s in SCALES},
     "plant_report": plant_report,
     "prereg": "data/2026-12-28-fragment-attribution-prereg.md",
     "items_master": {str(seed): items for seed, _, _, items in cluttered}}

R["diag_m0"] = {}
R["curve"] = {}
for s in SCALES:
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern = odd_kernel(s)
    bloom_min = max(1, int(round(BASE_BLOOM * s * s)))
    small_clean = [(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA),
                    [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs])
                   for _, im, objs in orig_bases]
    small_clut = [(seed, cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA),
                   [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs],
                   items)
                  for seed, im, objs, items in cluttered]
    R["diag_m0"][f"s={s}"] = {str(seed): contour_diag(im, items, s)
                              for seed, im, _, items in small_clut}
    entry = {}
    for m in MARGINS:
        floor = eff_floor(s, m)
        clean_bud = []
        for im, objs in small_clean:
            dets = detect_with(im, floor, bloom_min, kern)
            used = set(); per_bud = 0
            for d in dets:
                best, bd = None, 1e9
                for i, o in enumerate(objs):
                    if i in used or o["label"] != d.label:
                        continue
                    dist = math.hypot(d.cx - o["cx"], d.cy - o["cy"])
                    if dist < bd:
                        bd, best = dist, i
                if best is not None and bd <= max(38.0 * s, objs[best]["r"] * s * 1.1):
                    used.add(best)
                    if d.label == "bud":
                        per_bud += 1
            nbud = sum(1 for o in objs if o["label"] == "bud")
            clean_bud.append(per_bud / max(1, nbud))
        # pooled clean bud recall weighted by bud counts (bud counts equal weighting per scene is NOT used;
        # recompute exactly as bench pooled(): weighted by per-scene bud counts)
        bud_counts = [sum(1 for o in objs if o["label"] == "bud") for _, objs in small_clean]
        clean_bud_recall = round(sum(r * c for r, c in zip(clean_bud, bud_counts)) / sum(bud_counts), 4)
        tot_true = tot_rad = 0
        events = []
        for seed, im, objs, items in small_clut:
            dets = detect_with(im, floor, bloom_min, kern)
            res, passed = evaluate_items(dets, objs, items, s)
            tot_true += res["pass_true_subfloor"]["passed"]
            tot_rad += res["pass_radius_subfloor"]["passed"]
            for it, (hit, rec) in zip(items, passed):
                if hit:
                    ev = {"seed": seed, "idx": it["idx"], "r": it["r"], "shape": it["shape"],
                          "colour": it["colour"], "stratum": it["stratum"],
                          "nominal_area": it["nominal_area"], "cx": it["cx"], "cy": it["cy"],
                          "control": it["control"]}
                    if rec:
                        ev.update(rec)
                    events.append(ev)
        entry[f"m={m}"] = {"floor": floor, "clean_bud_recall": clean_bud_recall,
                           "true_sub_leak": tot_true, "radius_sub_leak": tot_rad,
                           "events": events}
        log({"stage": "cell", "s": s, "m": m, "floor": floor,
             "true_sub_leak": tot_true, "radius_sub_leak": tot_rad,
             "n_events": len(events)})
    R["curve"][f"s={s}"] = entry
    del small_clean, small_clut
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, ensure_ascii=False)

log({"stage": "DONE", "out": OUT})
