"""Posthoc for 2026-12-18 closure-point bench: rule-D bands (zero-leak),
relaxed D' (each leak count <=1) and D'' (sum <=1) sensitivity bands,
replication check vs 2026-12-04 at s=0.18/0.15, 1px-floor loss
attribution at s=0.17/0.16. All definitions frozen in
data/2026-12-18-closure-point-prereg.md."""
import json, os, sys
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO); os.chdir(REPO)
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

B = json.load(open(os.path.join(HERE, "2026-12-18-closure-point-bench.json")))
OLD = json.load(open(os.path.join(HERE, "2026-12-04-deepdown-band-bench.json")))
ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
WORK = "/tmp/bloom_closure_posthoc"; os.makedirs(WORK, exist_ok=True)
MARGINS = B["margins"]

def odd_kernel(s):
    k = int(round(7 * s))
    if k % 2 == 0: k += 1
    return max(3, k)

def eff_floor(s, m): return max(1, int(round(120 * s * s * (1 + m))))

out = {}
# --- replication: s=0.18 / 0.15 vs 2026-12-04, per-cell recall + both leaks ---
rep = {}
all_match = True
for s in (0.18, 0.15):
    cells = {}
    for m in MARGINS:
        k = f"m={m}"
        n = B["curve"][f"s={s}"][k]; o = OLD["curve"][f"s={s}"][k]
        cell = {
            "bud_recall_new": n["clean"]["bud_recall"], "bud_recall_old": o["clean"]["bud_recall"],
            "true_leak_new": n["cluttered"]["pass_true_subfloor"]["passed"],
            "true_leak_old": o["cluttered"]["pass_true_subfloor"]["passed"],
            "radius_leak_new": n["cluttered"]["pass_radius_subfloor"]["passed"],
            "radius_leak_old": o["cluttered"]["pass_radius_subfloor"]["passed"]}
        cell["match"] = (cell["bud_recall_new"] == cell["bud_recall_old"] and
                         cell["true_leak_new"] == cell["true_leak_old"] and
                         cell["radius_leak_new"] == cell["radius_leak_old"])
        all_match = all_match and cell["match"]
        cells[k] = cell
    rep[f"s={s}"] = cells
rep["all_match"] = all_match
out["replication"] = rep

# --- bands under D / D' / D'' ---
def band(feas):
    return [min(feas), max(feas)] if feas else None

bands = {}
for s in B["scales"]:
    curve = B["curve"][f"s={s}"]
    base = curve["m=0.0"]["clean"]["bud_recall"]
    feas = {"D_intent": [], "D_literal": [], "Dp_intent": [], "Dpp_intent": []}
    cells = {}
    for m in MARGINS:
        c = curve[f"m={m}"]
        lt = c["cluttered"]["pass_true_subfloor"]["passed"]
        lr = c["cluttered"]["pass_radius_subfloor"]["passed"]
        rec = c["clean"]["bud_recall"]
        cells[f"m={m}"] = {"floor": eff_floor(s, m), "bud_recall": rec,
                           "true_leak": lt, "radius_leak": lr}
        if rec >= base and lt == 0 and lr == 0: feas["D_intent"].append(m)
        if rec == base and lt == 0 and lr == 0: feas["D_literal"].append(m)
        if rec >= base and lt <= 1 and lr <= 1: feas["Dp_intent"].append(m)
        if rec >= base and lt + lr <= 1: feas["Dpp_intent"].append(m)
    floors = sorted({eff_floor(s, m) for m in MARGINS})
    bands[f"s={s}"] = {
        "base_bud_recall": base, "cells": cells,
        "feasible_D_intent": feas["D_intent"], "band_D_intent": band(feas["D_intent"]),
        "feasible_D_literal": feas["D_literal"], "band_D_literal": band(feas["D_literal"]),
        "feasible_Dp_intent": feas["Dp_intent"], "band_Dp_intent": band(feas["Dp_intent"]),
        "feasible_Dpp_intent": feas["Dpp_intent"], "band_Dpp_intent": band(feas["Dpp_intent"]),
        "floors_in_D_band": sorted({eff_floor(s, m) for m in feas["D_intent"]}),
        "distinct_floors": floors, "n_distinct_floors": len(floors),
        "baseline_collapsed": base < 0.5}
out["bands"] = bands

# --- 1px-floor attribution at s=0.17 / 0.16 ---
def contours_of(image, kernel_size):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts]

attr = {}
for s in (0.17, 0.16):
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
        "morph_share_of_lost": round(len(morph) / len(lost), 4) if lost else None,
        "raw_areas_sorted": sorted(r["raw_area_1px"] for r in rows if r["raw_area_1px"] is not None),
        "morph_radii": sorted(r["r"] for r in morph)}
out["attribution_1px"] = attr

json.dump(out, open(os.path.join(HERE, "2026-12-18-closure-point-posthoc.json"), "w"),
          indent=2, ensure_ascii=False)
print(json.dumps({"replication_all_match": all_match,
                  "bands": {k: {"base": v["base_bud_recall"], "D": v["band_D_intent"],
                                "Dp": v["band_Dp_intent"], "Dpp": v["band_Dpp_intent"]}
                            for k, v in bands.items()},
                  "attr": {k: {"lost": v["n_lost_at_m0_by_contour"], "morph": v["morph_loss"],
                               "floor": v["floor_loss"], "share": v["morph_share_of_lost"]}
                           for k, v in attr.items()}}, indent=2, ensure_ascii=False))
