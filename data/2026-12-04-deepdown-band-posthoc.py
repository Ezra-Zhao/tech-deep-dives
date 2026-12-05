"""Posthoc for 2026-12-04 deepdown band bench: rule-D feasible bands
(both readings), 1px-floor loss attribution at s=0.15/0.10 (frozen in
prereg), distinct-floor census per scale, replication check vs
2026-11-19 s=0.22 anchor."""
import json, math, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO); os.chdir(REPO)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

B = json.load(open(os.path.join(HERE, "2026-12-04-deepdown-band-bench.json")))
OLD = json.load(open(os.path.join(HERE, "2026-11-19-downscale-margin-bench.json")))
ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
WORK = "/tmp/bloom_deepdown_posthoc"; os.makedirs(WORK, exist_ok=True)
MARGINS = B["margins"]

def odd_kernel(s):
    k = int(round(7 * s))
    if k % 2 == 0: k += 1
    return max(3, k)

def eff_floor(s, m): return max(1, int(round(120 * s * s * (1 + m))))

out = {}
# --- replication check: s=0.22 vs 2026-11-19 ---
rep = {}
for m in MARGINS:
    k = f"m={m}"
    new = B["curve"]["s=0.22"][k]["clean"]["bud_recall"]
    old = OLD["curve"]["s=0.22"][k]["clean"]["bud_recall"]
    rep[k] = {"new": new, "old": old, "match": new == old}
rep["tail_bud_min_new"] = B["orig_tail_vs_s"]["s=0.22"]["bud"]["min"]
rep["tail_bud_min_old"] = OLD["orig_tail_vs_s"]["s=0.22"]["bud"]["min"]
rep["tail_bud_missing_new"] = B["orig_tail_vs_s"]["s=0.22"]["bud_missing"]
rep["tail_bud_missing_old"] = OLD["orig_tail_vs_s"]["s=0.22"]["bud_missing"]
rep["all_match"] = all(v["match"] for v in rep.values() if isinstance(v, dict)) and \
    rep["tail_bud_min_new"] == rep["tail_bud_min_old"] and rep["tail_bud_missing_new"] == rep["tail_bud_missing_old"]
out["replication_s022"] = rep

# --- rule D bands ---
bands = {}
for s in B["scales"]:
    curve = B["curve"][f"s={s}"]
    base = curve["m=0.0"]["clean"]["bud_recall"]
    feas_intent, feas_literal = [], []
    for m in MARGINS:
        c = curve[f"m={m}"]
        leak_ok = c["cluttered"]["pass_true_subfloor"]["passed"] == 0 and \
                  c["cluttered"]["pass_radius_subfloor"]["passed"] == 0
        if leak_ok and c["clean"]["bud_recall"] >= base: feas_intent.append(m)
        if leak_ok and c["clean"]["bud_recall"] == base: feas_literal.append(m)
    floors = sorted({eff_floor(s, m) for m in MARGINS})
    bands[f"s={s}"] = {
        "base_bud_recall": base,
        "feasible_intent": feas_intent, "feasible_literal": feas_literal,
        "band_intent": [min(feas_intent), max(feas_intent)] if feas_intent else None,
        "band_literal": [min(feas_literal), max(feas_literal)] if feas_literal else None,
        "distinct_floors": floors, "n_distinct_floors": len(floors),
        "baseline_collapsed": base < 0.5}
out["bands"] = bands

# --- 1px-floor attribution at s=0.15 / 0.10 ---
def contours_of(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts]

attr = {}
for s in (0.15, 0.10):
    w, h = int(round(1280 * s)), int(round(960 * s))
    kern = odd_kernel(s); floor0 = eff_floor(s, 0.0)
    rows = []
    for seed, nb, nd in ORIG:
        p = os.path.join(WORK, f"scene_{seed}.jpg")
        truth = generate_image(p, nb, nd, seed=seed)
        img = cv2.imread(p)
        small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
        cnts = contours_of(small, kern)
        for o in truth["objects"]:
            if o["label"] != "bud": continue
            cx, cy = o["cx"] * s, o["cy"] * s
            a = None
            for c, ar in cnts:
                if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
                    a = ar; break
            rows.append({"seed": seed, "r": o["r"], "raw_area_1px": None if a is None else round(a, 1)})
    lost = [r for r in rows if r["raw_area_1px"] is None or r["raw_area_1px"] < floor0]
    morph = [r for r in rows if r["raw_area_1px"] is None]
    floor_lost = [r for r in rows if r["raw_area_1px"] is not None and r["raw_area_1px"] < floor0]
    alive = [r for r in rows if r["raw_area_1px"] is not None and r["raw_area_1px"] >= floor0]
    attr[f"s={s}"] = {"floor_m0": floor0, "kernel": kern, "n_buds": len(rows),
        "n_lost_at_m0_by_contour": len(lost), "morph_loss": len(morph),
        "floor_loss": len(floor_lost), "alive": len(alive),
        "raw_areas_sorted": sorted(r["raw_area_1px"] for r in rows if r["raw_area_1px"] is not None),
        "morph_radii": sorted(r["r"] for r in morph)}
out["attribution_1px"] = attr

json.dump(out, open(os.path.join(HERE, "2026-12-04-deepdown-band-posthoc.json"), "w"),
          indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
