"""Downscale pixel-count bench (2026-12-08). Prereg: data/2026-12-08-downscale-pixelcount-prereg.md"""
import json, math, os, sys
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-06-floor-rounding-bench.json"
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_floorround_bench"
os.makedirs(WORK, exist_ok=True)

from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
SCALES = [0.30, 0.22, 0.18, 0.15, 0.12, 0.10]
MODES = ["round", "floor", "ceil"]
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


def floor_mode(s, mode):
    x = BASE_MIN * s * s
    if mode == "round":
        v = int(round(x))
    elif mode == "floor":
        v = math.floor(x)
    else:
        v = math.ceil(x)
    return max(1, v)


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


def gt_areas(image, objects, s):
    """Normalised contour area of the contour holding each GT centre (m=0 floor)."""
    cnts = contours_of(image, odd_kernel(s))
    floor = BASE_MIN * s * s
    rows = []
    for o in objects:
        cx, cy = o["cx"] * s, o["cy"] * s
        a = None
        for c, ar in cnts:
            if ar >= floor and cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
                a = ar / (s * s)
                break
        rows.append({"label": o["label"], "r": o["r"], "area_norm": None if a is None else round(a, 1)})
    return rows


def quantiles(vals):
    if not vals:
        return None
    v = np.array(vals)
    return {"n": len(v), "min": round(float(v.min()), 1),
            "p5": round(float(np.percentile(v, 5)), 1),
            "p25": round(float(np.percentile(v, 25)), 1),
            "median": round(float(np.median(v)), 1),
            "p75": round(float(np.percentile(v, 75)), 1),
            "max": round(float(v.max()), 1)}


# ---------- clutter planting: verbatim plan/rng from 2026-10-30 / 2026-11-08 ----------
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
    return out, items


def detect_ca(image, min_area, bloom_min, kernel_size):
    det = ColorSegmentationDetector(min_area=int(min_area),
                                    bloom_area_min=int(bloom_min),
                                    morph_kernel=int(kernel_size))
    return det.detect(image)


def evaluate(dets, objects, items, s):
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
        if hit:
            taken.add(best)
        passed.append(hit)
    fp = len(dets) - tp
    fn = len(objects) - tp
    prec = tp / (tp + fp) if tp + fp else 1.0
    rec = tp / len(objects) if objects else 1.0
    res = {"tp": tp, "fp": fp, "fn": fn, "precision": round(prec, 4), "recall": round(rec, 4),
           "f1": round(2 * prec * rec / (prec + rec), 4) if prec + rec else 0.0,
           "bud_recall": round(per["bud"] / max(1, sum(1 for o in objects if o["label"] == "bud")), 4),
           "bloom_recall": round(per["bloom"] / max(1, sum(1 for o in objects if o["label"] == "bloom")), 4),
           "det_total": len(dets), "clutter_passed": int(sum(passed))}

    def rate(sel):
        sub = [(it, p) for it, p in zip(items, passed) if sel(it)]
        return {"passed": int(sum(p for _, p in sub)), "total": len(sub),
                "rate": round(sum(p for _, p in sub) / len(sub), 4) if sub else None}
    res["pass_true_subfloor"] = rate(lambda it: it["stratum"] == "subfloor" and it["nominal_area"] < 120)
    res["pass_r6_square"] = rate(lambda it: it["r"] == 6 and it["shape"] == "square")
    res["pass_radius_subfloor"] = rate(lambda it: it["stratum"] == "subfloor")
    res["pass_by_radius"] = {f"r={r}": rate(lambda it, r=r: it["r"] == r and not it["control"])
                             for r in SUB_R + MID_R + LARGE_R}
    res["pass_mid"] = rate(lambda it: it["stratum"] == "mid")
    res["pass_large"] = rate(lambda it: it["stratum"] == "large")
    res["pass_control"] = rate(lambda it: it["control"])
    return res


def pooled(rows):
    tp = sum(r["tp"] for r in rows); fp = sum(r["fp"] for r in rows); fn = sum(r["fn"] for r in rows)
    prec = tp / (tp + fp) if tp + fp else 1.0; rec = tp / (tp + fn) if tp + fn else 1.0
    out = {"tp": tp, "fp": fp, "fn": fn, "precision": round(prec, 4), "recall": round(rec, 4),
           "f1": round(2 * prec * rec / (prec + rec), 4) if prec + rec else 0.0,
           "det_total": sum(r["det_total"] for r in rows),
           "clutter_passed": sum(r["clutter_passed"] for r in rows)}
    for key in ("pass_true_subfloor", "pass_r6_square", "pass_radius_subfloor", "pass_mid", "pass_large", "pass_control"):
        p = sum(r[key]["passed"] for r in rows); t = sum(r[key]["total"] for r in rows)
        out[key] = {"passed": p, "total": t, "rate": round(p / t, 4) if t else None}
    merged = {}
    for r in rows:
        for k, v in r["pass_by_radius"].items():
            mm = merged.setdefault(k, {"passed": 0, "total": 0})
            mm["passed"] += v["passed"]; mm["total"] += v["total"]
    for v in merged.values():
        v["rate"] = round(v["passed"] / v["total"], 4) if v["total"] else None
    out["pass_by_radius"] = merged
    return out


# ---------- PX detector: same mask/morph, area = connected-component pixel count ----------
from detector.base import Detection

def detect_px(image, min_area, bloom_min, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, ker)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, ker)
    n, lab, stats, cent = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8), 8)
    dets = []
    for i in range(1, n):
        area = int(stats[i, cv2.CC_STAT_AREA])
        if area < min_area:
            continue
        x, y, w, h = (int(stats[i, cv2.CC_STAT_LEFT]), int(stats[i, cv2.CC_STAT_TOP]),
                      int(stats[i, cv2.CC_STAT_WIDTH]), int(stats[i, cv2.CC_STAT_HEIGHT]))
        label = "bloom" if area >= bloom_min else "bud"
        dets.append(Detection(x=x, y=y, w=w, h=h, label=label, confidence=0.9))
    return dets

# ---------- Part A: single-shape downscale dual measurement ----------
W2 = H2 = 240
BG = (40, 120, 40); PINK = (147, 20, 255)
A_SCALES = [1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.22, 0.15]

def poly_pts(cx, cy, R, n, rot):
    return np.array([[int(round(cx + R*math.cos(rot + 2*math.pi*k/n))),
                      int(round(cy + R*math.sin(rot + 2*math.pi*k/n)))] for k in range(n)], np.int32)

def draw_shape(shape, rep):
    img = np.zeros((H2, W2, 3), np.uint8); img[:] = BG
    rng = np.random.default_rng(7000 + rep)
    cx = W2//2 + int(rng.integers(-6, 7)); cy = H2//2 + int(rng.integers(-6, 7))
    rot = math.radians(5*rep)
    if shape == "circle6":
        cv2.circle(img, (cx, cy), 6, PINK, -1); nom = math.pi*36
    elif shape == "square11":
        cv2.rectangle(img, (cx-5, cy-5), (cx-5+11, cy-5+11), PINK, -1); nom = 121.0
    elif shape == "triangle17":
        cv2.fillPoly(img, [poly_pts(cx, cy, 10, 3, rot)], PINK); nom = (math.sqrt(3)/4)*17*17
    elif shape == "pentagon10":
        cv2.fillPoly(img, [poly_pts(cx, cy, 10, 5, rot)], PINK); nom = 2.5*100*math.sin(math.radians(72))
    elif shape == "hexagon7":
        cv2.fillPoly(img, [poly_pts(cx, cy, 7, 6, rot)], PINK); nom = (3*math.sqrt(3)/2)*49
    elif shape == "diamond16":
        pts = np.array([[cx, cy-8], [cx+8, cy], [cx, cy+8], [cx-8, cy]], np.int32)
        cv2.fillPoly(img, [pts], PINK); nom = 128.0
    elif shape == "circle12":
        cv2.circle(img, (cx, cy), 12, PINK, -1); nom = math.pi*144
    elif shape == "square21":
        cv2.rectangle(img, (cx-10, cy-10), (cx-10+21, cy-10+21), PINK, -1); nom = 441.0
    return img, (cx, cy), nom

SHAPES = ["circle6","square11","triangle17","pentagon10","hexagon7","diamond16","circle12","square21"]

def measure_down(img, cx, cy, s, arm):
    small = img if s == 1.0 else cv2.resize(img, (int(round(W2*s)), int(round(H2*s))), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    if arm == "full":
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (odd_kernel(s), odd_kernel(s)))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    x, y = int(round(cx*s)), int(round(cy*s))
    ca = None
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        if cv2.pointPolygonTest(c, (float(cx*s), float(cy*s)), False) >= 0:
            ca = float(cv2.contourArea(c)) / (s*s); break
    px = None
    n, lab = cv2.connectedComponents((m > 0).astype(np.uint8))
    if 0 <= y < lab.shape[0] and 0 <= x < lab.shape[1] and lab[y, x] > 0:
        px = float(np.count_nonzero(lab == lab[y, x])) / (s*s)
    return ca, px

R = {"prereg": "data/2026-12-08-downscale-pixelcount-prereg.md", "partA": [], "partB": {}}
bgimg = np.zeros((H2, W2, 3), np.uint8); bgimg[:] = BG
assert ColorSegmentationDetector._petal_mask(cv2.cvtColor(bgimg, cv2.COLOR_BGR2HSV)).max() == 0
for shape in SHAPES:
    for rep in range(16):
        img, (cx, cy), nom = draw_shape(shape, rep)
        for s in A_SCALES:
            for arm in ("full", "none"):
                ca, px = measure_down(img, cx, cy, s, arm)
                R["partA"].append({"shape": shape, "rep": rep, "s": s, "arm": arm,
                                   "nominal": round(nom, 1),
                                   "norm_ca": None if ca is None else round(ca, 2),
                                   "norm_px": None if px is None else round(px, 2)})
    log({"stage": "partA", "shape": shape})

orig_bases = []
for seed, nb, nd in ORIG:
    img, objs = load_scene(seed, nb, nd)
    orig_bases.append((seed, img, objs))
cluttered = []; plant_report = {}
for seed, img, objs in orig_bases:
    cimg, items = plant_clutter(img, objs, seed)
    cluttered.append((seed, cimg, objs, items)); plant_report[str(seed)] = len(items)
R["plant_report"] = plant_report
log({"stage": "planted", "report": plant_report})

for s in SCALES:
    w, h = int(round(1280*s)), int(round(960*s))
    kern = odd_kernel(s)
    bloom_min = max(1, int(round(BASE_BLOOM*s*s)))
    small_clean = [(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA),
                    [{"label": o["label"], "cx": o["cx"]*s, "cy": o["cy"]*s, "r": o["r"]*s} for o in objs])
                   for _, im, objs in orig_bases]
    small_clut = [(cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA),
                   [{"label": o["label"], "cx": o["cx"]*s, "cy": o["cy"]*s, "r": o["r"]*s} for o in objs], items)
                  for _, im, objs, items in cluttered]
    bud_counts = [sum(1 for o in objs if o["label"] == "bud") for _, objs in small_clean]
    bloom_counts = [sum(1 for o in objs if o["label"] == "bloom") for _, objs in small_clean]
    entry = {}
    for arm_name, detfn in (("CA", detect_ca), ("PX", detect_px)):
        modes = MODES if arm_name == "PX" else ["round"]
        for mode in modes:
            floor = floor_mode(s, mode)
            clean_rows = [evaluate(detfn(im, floor, bloom_min, kern), objs, [], s) for im, objs in small_clean]
            clut_rows = [evaluate(detfn(im, floor, bloom_min, kern), objs, items, s) for im, objs, items in small_clut]
            cp = pooled(clean_rows); kp = pooled(clut_rows)
            for pooled_res, rows_ in ((cp, clean_rows), (kp, clut_rows)):
                pooled_res["bud_recall"] = round(sum(r["bud_recall"]*c for r, c in zip(rows_, bud_counts))/sum(bud_counts), 4)
                pooled_res["bloom_recall"] = round(sum(r["bloom_recall"]*c for r, c in zip(rows_, bloom_counts))/sum(bloom_counts), 4)
            entry[arm_name + "_" + mode] = {"floor": floor, "bloom_min": bloom_min, "kernel": kern, "clean": cp, "cluttered": kp}
            log({"stage": "cell", "s": s, "arm": arm_name, "mode": mode, "floor": floor,
                 "clean_bud_recall": cp["bud_recall"], "true_sub_leak": kp["pass_true_subfloor"], "clut_f1": kp["f1"]})
    R["partB"][f"s={s}"] = entry
    with open(OUT, "w") as f: json.dump(R, f, indent=1, ensure_ascii=False)
log({"stage": "DONE", "out": OUT})
