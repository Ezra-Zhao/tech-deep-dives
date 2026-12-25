"""Segmentation-loss decomposition bench (2026-12-24).

Pool item 49 / follows 2026-12-17: at s=0.10, 68 of 76 buds are seg_loss
(raw mask has no contour containing the centre). 2x2 factorial:
downscale {INTER_AREA, INTER_NEAREST} x HSV {standard, widened}, plus
per-bud window diagnostics and U-LINEAR vs U-CUBIC arms.
Design frozen in data/2026-12-24-segloss-decomp-prereg.md.
Usage: .venv/bin/python 2026-12-24-segloss-decomp-bench.py <repo> <out_json>
"""
import json, math, os, sys, time
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-24-segloss-decomp-bench.json"
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_segloss_bench"
os.makedirs(WORK, exist_ok=True)

from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
S = 0.10
COLORS = {"pink": (147, 20, 255), "white": (245, 245, 245), "yellow": (0, 215, 255),
          "blue": (255, 0, 0)}
SUB_R = [3, 4, 5, 6]
MID_R = [7, 10]
LARGE_R = [14]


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
    return out, items


# ---------- masks ----------
def petal_mask(hsv, wide=False):
    if not wide:
        return ColorSegmentationDetector._petal_mask(hsv)
    pink = cv2.inRange(hsv, (117, 30, 30), (178, 255, 255))
    white = cv2.inRange(hsv, (0, 0, 150), (179, 90, 255))
    yellow = cv2.inRange(hsv, (10, 60, 60), (48, 255, 255))
    return cv2.bitwise_or(cv2.bitwise_or(pink, white), yellow)


def morph(mask, k):
    if k and k > 1:
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, ker)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
        return m
    return mask


def detections_from_mask(mask, min_area, bloom_min):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dets = []
    for c in cnts:
        area = cv2.contourArea(c)
        if area < min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        dets.append(type("D", (), {"cx": x + w / 2, "cy": y + h / 2,
                                   "label": "bloom" if area >= bloom_min else "bud"})())
    return dets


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
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(prec, 4), "recall": round(rec, 4),
            "f1": round(2 * prec * rec / (prec + rec), 4) if prec + rec else 0.0,
            "bud_recall": round(per["bud"] / max(1, sum(1 for o in objects if o["label"] == "bud")), 4),
            "bloom_recall": round(per["bloom"] / max(1, sum(1 for o in objects if o["label"] == "bloom")), 4),
            "det_total": len(dets), "clutter_passed": int(sum(passed))}


def pooled(rows):
    tp = sum(r["tp"] for r in rows); fp = sum(r["fp"] for r in rows); fn = sum(r["fn"] for r in rows)
    prec = tp / (tp + fp) if tp + fp else 1.0; rec = tp / (tp + fn) if tp + fn else 1.0
    nb = sum(r["_nb"] for r in rows); nl = sum(r["_nl"] for r in rows)
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(prec, 4), "recall": round(rec, 4),
            "f1": round(2 * prec * rec / (prec + rec), 4) if prec + rec else 0.0,
            "det_total": sum(r["det_total"] for r in rows),
            "clutter_passed": sum(r["clutter_passed"] for r in rows),
            "bud_recall": round(sum(r["bud_recall"] * r["_nb"] for r in rows) / nb, 4),
            "bloom_recall": round(sum(r["bloom_recall"] * r["_nl"] for r in rows) / nl, 4)}


def containing_area(mask, cx, cy):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
            return float(cv2.contourArea(c))
    return None


def attribution(images_objs, wide, kernel=3, floor=1):
    cnt = {"seg_loss": 0, "morph_loss": 0, "floor_loss": 0, "survives": 0, "total": 0}
    seg_ids = []
    for si, (image, objs) in enumerate(images_objs):
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        raw = petal_mask(hsv, wide)
        post = morph(raw, kernel)
        for oi, o in enumerate(objs):
            if o["label"] != "bud":
                continue
            cnt["total"] += 1
            a_raw = containing_area(raw, o["cx"], o["cy"])
            if a_raw is None or a_raw < 1:
                cnt["seg_loss"] += 1
                seg_ids.append((si, oi))
                continue
            a_post = containing_area(post, o["cx"], o["cy"])
            if a_post is None or a_post < 1:
                cnt["morph_loss"] += 1
                continue
            if a_post < floor:
                cnt["floor_loss"] += 1
            else:
                cnt["survives"] += 1
    return cnt, seg_ids


def scaled_objs(objs, s):
    return [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs]


R = {"s": S, "prereg": "data/2026-12-24-segloss-decomp-prereg.md",
     "wide_rule": "H +-8 (pink 117-178, yellow 10-48), S lower -20 (pink 30, white upper 90, yellow 60), V lower -20 (pink 30, white 150, yellow 60)"}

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
R["plant_report"] = plant_report
log({"stage": "planted", "report": plant_report})

w, h = int(round(1280 * S)), int(round(960 * S))
objs_s = [scaled_objs(objs, S) for _, _, objs in orig_bases]
items_list = [items for _, _, _, items in cluttered]

ARMS = {
    "AA": dict(interp=cv2.INTER_AREA, wide=False),
    "AN": dict(interp=cv2.INTER_NEAREST, wide=False),
    "WA": dict(interp=cv2.INTER_AREA, wide=True),
    "WN": dict(interp=cv2.INTER_NEAREST, wide=True),
}
R["arms"] = {}
seg_ids_by_arm = {}
for name, cfg in ARMS.items():
    clean_small = [cv2.resize(im, (w, h), interpolation=cfg["interp"]) for _, im, _ in orig_bases]
    clut_small = [cv2.resize(im, (w, h), interpolation=cfg["interp"]) for _, im, _, _ in cluttered]
    att, seg_ids = attribution(list(zip(clean_small, objs_s)), cfg["wide"])
    seg_ids_by_arm[name] = seg_ids
    clean_rows, clut_rows = [], []
    for im, objs in zip(clean_small, objs_s):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        m = morph(petal_mask(hsv, cfg["wide"]), 3)
        dets = detections_from_mask(m, 1, 9)
        r = evaluate(dets, objs, [], S)
        r["_nb"] = sum(1 for o in objs if o["label"] == "bud"); r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
        clean_rows.append(r)
    for im, objs, items in zip(clut_small, objs_s, items_list):
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        m = morph(petal_mask(hsv, cfg["wide"]), 3)
        dets = detections_from_mask(m, 1, 9)
        r = evaluate(dets, objs, items, S)
        r["_nb"] = sum(1 for o in objs if o["label"] == "bud"); r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
        clut_rows.append(r)
    R["arms"][name] = {"attribution": att, "clean": pooled(clean_rows), "cluttered": pooled(clut_rows)}
    log({"stage": "arm", "arm": name, "attribution": att,
         "clean_bud_recall": R["arms"][name]["clean"]["bud_recall"],
         "clut_passed": R["arms"][name]["cluttered"]["clutter_passed"],
         "clut_fp": R["arms"][name]["cluttered"]["fp"]})

# per-bud window diagnostics for AA seg_loss buds
aa_small = [cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) for _, im, _ in orig_bases]
diag = []
for si, oi in seg_ids_by_arm["AA"]:
    seed, img, objs = orig_bases[si]
    o = objs[oi]
    small = aa_small[si]
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    m_std = petal_mask(hsv, False)
    m_wide = petal_mask(hsv, True)
    cx, cy = o["cx"] * S, o["cy"] * S
    def window_count(mask, rad=2):
        x0, x1 = max(0, int(round(cx)) - rad), min(mask.shape[1], int(round(cx)) + rad + 1)
        y0, y1 = max(0, int(round(cy)) - rad), min(mask.shape[0], int(round(cy)) + rad + 1)
        return int((mask[y0:y1, x0:x1] > 0).sum())
    hsv_full = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m_full = petal_mask(hsv_full, False)
    centre_full = bool(m_full[int(round(o["cy"])), int(round(o["cx"]))] > 0)
    diag.append({"scene": seed, "obj_idx": oi, "r": o["r"],
                 "win_std": window_count(m_std), "win_wide": window_count(m_wide),
                 "centre_hit_fullres": centre_full})
R["aa_segloss_diag"] = diag
R["diag_summary"] = {
    "n": len(diag),
    "win_std_zero": int(sum(1 for d in diag if d["win_std"] == 0)),
    "win_wide_zero": int(sum(1 for d in diag if d["win_wide"] == 0)),
    "win_std_positive": int(sum(1 for d in diag if d["win_std"] > 0)),
    "centre_hit_fullres": int(sum(1 for d in diag if d["centre_hit_fullres"])),
}
log({"stage": "diag", **R["diag_summary"]})

# U arms: LINEAR vs CUBIC
R["u_arms"] = {}
for name, interp in (("LINEAR", cv2.INTER_LINEAR), ("CUBIC", cv2.INTER_CUBIC)):
    small = [cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) for _, im, _ in orig_bases]
    up = [cv2.resize(im, (1280, 960), interpolation=interp) for im in small]
    clut_small_u = [cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) for _, im, _, _ in cluttered]
    clut_up = [cv2.resize(im, (1280, 960), interpolation=interp) for im in clut_small_u]
    objs_base = [objs for _, _, objs in orig_bases]
    att_u, _ = attribution(list(zip(up, objs_base)), False, kernel=7, floor=120)
    clean_rows, clut_rows = [], []
    det = ColorSegmentationDetector(min_area=120, bloom_area_min=900, morph_kernel=7)
    for im, objs in zip(up, objs_base):
        dets0 = det.detect(im)
        dets = [type("D", (), {"cx": d.cx, "cy": d.cy, "label": d.label})() for d in dets0]
        r = evaluate(dets, objs, [], 1.0)
        r["_nb"] = sum(1 for o in objs if o["label"] == "bud"); r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
        clean_rows.append(r)
    for im, objs, items in zip(clut_up, objs_base, items_list):
        dets0 = det.detect(im)
        dets = [type("D", (), {"cx": d.cx, "cy": d.cy, "label": d.label})() for d in dets0]
        r = evaluate(dets, objs, items, 1.0)
        r["_nb"] = sum(1 for o in objs if o["label"] == "bud"); r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
        clut_rows.append(r)
    R["u_arms"][name] = {"attribution": att_u, "clean": pooled(clean_rows), "cluttered": pooled(clut_rows)}
    log({"stage": "u_arm", "arm": name, "attribution": att_u,
         "bud_recall": R["u_arms"][name]["clean"]["bud_recall"]})

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
log({"stage": "DONE", "out": OUT})
