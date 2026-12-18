"""Deep-scale kernel/route comparison bench (2026-12-17).

Fulfils pool item 42 / 2026-12-04 open question: at s in {0.15,0.12,0.10},
compare P (kernel odd(7s)>=3), K1 (kernel 1 = no morphology) and U
(INTER_LINEAR upscale back to 1280x960, original params). Scenes, clutter
planting and scoring verbatim from 2026-12-04 / 2026-11-19.
Design frozen in data/2026-12-17-deepdown-kernel-prereg.md.
Usage: .venv/bin/python 2026-12-17-deepdown-kernel-bench.py <repo> <out_json>
"""
import json, math, os, sys, time
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2] if len(sys.argv) > 2 else "2026-12-17-deepdown-kernel-bench.json"
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_deepdown_kernel_bench"
os.makedirs(WORK, exist_ok=True)

from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
SCALES = [0.15, 0.12, 0.10]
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


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def load_scene(seed, nb, nd):
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    return cv2.imread(p), truth["objects"]


# ---------- clutter planting: verbatim from 2026-12-04 ----------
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


def detect_with(image, min_area, bloom_min, kernel_size):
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
    nb = sum(r["_nb"] for r in rows); nl = sum(r["_nl"] for r in rows)
    out["bud_recall"] = round(sum(r["bud_recall"] * r["_nb"] for r in rows) / nb, 4)
    out["bloom_recall"] = round(sum(r["bloom_recall"] * r["_nl"] for r in rows) / nl, 4)
    return out


# ---------- three-level attribution ----------
def mask_stages(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    raw = ColorSegmentationDetector._petal_mask(hsv)
    if kernel_size and kernel_size > 1:
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        m = cv2.morphologyEx(raw, cv2.MORPH_CLOSE, ker)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    else:
        m = raw
    return raw, m


def containing_area(mask, cx, cy):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
            return float(cv2.contourArea(c))
    return None


def attribution(images_objs, kernel_size, floor):
    """images_objs: list of (image, objects in image coords). Returns counts."""
    cnt = {"seg_loss": 0, "morph_loss": 0, "floor_loss": 0, "survives": 0, "total": 0}
    for image, objs in images_objs:
        raw, post = mask_stages(image, kernel_size)
        for o in objs:
            if o["label"] != "bud":
                continue
            cnt["total"] += 1
            a_raw = containing_area(raw, o["cx"], o["cy"])
            if a_raw is None or a_raw < 1:
                cnt["seg_loss"] += 1
                continue
            a_post = containing_area(post, o["cx"], o["cy"])
            if a_post is None or a_post < 1:
                cnt["morph_loss"] += 1
                continue
            if a_post < floor:
                cnt["floor_loss"] += 1
            else:
                cnt["survives"] += 1
    return cnt


def scaled_objs(objs, s):
    return [{"label": o["label"], "cx": o["cx"] * s, "cy": o["cy"] * s, "r": o["r"] * s} for o in objs]


def run_arm(images, objs_list, items_list, s_eval, min_area, bloom_min, kernel):
    clean_rows, clut_rows = [], []
    times = []
    for im, objs in zip(images, objs_list):
        t0 = time.perf_counter()
        dets = detect_with(im, min_area, bloom_min, kernel)
        times.append(time.perf_counter() - t0)
        r = evaluate(dets, objs, [], s_eval)
        r["_nb"] = sum(1 for o in objs if o["label"] == "bud")
        r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
        clean_rows.append(r)
    for im, objs, items in zip(images, objs_list, items_list):
        pass  # cluttered images passed separately below
    return clean_rows, times


R = {"base_params": {"min_area": BASE_MIN, "bloom_area_min": BASE_BLOOM, "morph_kernel": BASE_KERNEL},
     "scales": SCALES, "arms": ["P", "K1", "U"],
     "prereg": "data/2026-12-17-deepdown-kernel-prereg.md"}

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

R["results"] = {}
for s in SCALES:
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern_p = odd_kernel(s)
    floor_p = max(1, int(round(BASE_MIN * s * s)))
    bloom_p = max(1, int(round(BASE_BLOOM * s * s)))
    small_clean = [cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) for _, im, _ in orig_bases]
    small_clut = [cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA) for _, im, _, _ in cluttered]
    objs_s = [scaled_objs(objs, s) for _, _, objs in orig_bases]
    objs_base = [objs for _, _, objs in orig_bases]
    items_list = [items for _, _, _, items in cluttered]
    up_clean = [cv2.resize(im, (1280, 960), interpolation=cv2.INTER_LINEAR) for im in small_clean]
    up_clut = [cv2.resize(im, (1280, 960), interpolation=cv2.INTER_LINEAR) for im in small_clut]

    arms = {
        "P": dict(clean=small_clean, clut=small_clut, objs=objs_s, s_eval=s,
                  min_area=floor_p, bloom_min=bloom_p, kernel=kern_p),
        "K1": dict(clean=small_clean, clut=small_clut, objs=objs_s, s_eval=s,
                   min_area=floor_p, bloom_min=bloom_p, kernel=1),
        "U": dict(clean=up_clean, clut=up_clut, objs=objs_base, s_eval=1.0,
                  min_area=BASE_MIN, bloom_min=BASE_BLOOM, kernel=BASE_KERNEL),
    }
    entry = {"kernel_P": kern_p, "floor_P": floor_p, "bloom_min_P": bloom_p, "arms": {}}
    for name, cfg in arms.items():
        clean_rows, times = [], []
        for im, objs in zip(cfg["clean"], cfg["objs"]):
            t0 = time.perf_counter()
            dets = detect_with(im, cfg["min_area"], cfg["bloom_min"], cfg["kernel"])
            times.append(round(time.perf_counter() - t0, 4))
            r = evaluate(dets, objs, [], cfg["s_eval"])
            r["_nb"] = sum(1 for o in objs if o["label"] == "bud")
            r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
            clean_rows.append(r)
        clut_rows = []
        for im, objs, items in zip(cfg["clut"], cfg["objs"], items_list):
            dets = detect_with(im, cfg["min_area"], cfg["bloom_min"], cfg["kernel"])
            r = evaluate(dets, objs, items, cfg["s_eval"])
            r["_nb"] = sum(1 for o in objs if o["label"] == "bud")
            r["_nl"] = sum(1 for o in objs if o["label"] == "bloom")
            clut_rows.append(r)
        att = attribution(list(zip(cfg["clean"], cfg["objs"])), cfg["kernel"], cfg["min_area"])
        entry["arms"][name] = {"clean": pooled(clean_rows), "cluttered": pooled(clut_rows),
                              "attribution": att,
                              "detect_times_s": times,
                              "detect_median_s": round(float(np.median(times)), 4)}
        log({"stage": "arm", "s": s, "arm": name,
             "bud_recall": entry["arms"][name]["clean"]["bud_recall"],
             "clean_prec": entry["arms"][name]["clean"]["precision"],
             "clut_passed": entry["arms"][name]["cluttered"]["clutter_passed"],
             "attribution": att, "median_s": entry["arms"][name]["detect_median_s"]})
    R["results"][f"s={s}"] = entry
    with open(OUT, "w") as f:
        json.dump(R, f, indent=2, ensure_ascii=False)

log({"stage": "DONE", "out": OUT})
