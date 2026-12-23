"""Posthoc (NOT preregistered): center-row half-extent of alone buds.

Hypothesis raised by the bench result: the max-x half-extent overstates the
extent that matters at the bridge's center height for the 45-degree (mid)
ellipse. Measure, per (r, rot), the half-extent restricted to contour points
with |y - cy| <= 1, recompute g_act_row = g + (r - e_row), and re-test the
step. Labelled posthoc in the article.
"""
import json, os, sys
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO)
os.chdir(REPO)
from simulator.generate import _foliage_background, PINK_BUD
from detector.color_segmentation import ColorSegmentationDetector

W0, H0 = 1280, 960
BG_SEEDS = [7001, 7002, 7003, 7004, 7005, 7006]


def mask_of(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    return m


def contours_of(image):
    m = mask_of(image)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c)) >= 120]


def containing(contours, x, y):
    for c, a in contours:
        if cv2.pointPolygonTest(c, (float(x), float(y)), False) >= 0:
            return (c, a)
    return None


def draw_bud_fixed(img, cx, cy, r, rot_deg):
    cv2.ellipse(img, (cx, cy), (int(r * 0.55), r), float(rot_deg), 0, 360, PINK_BUD, -1)
    cv2.ellipse(img, (cx, cy), (int(r * 0.55), r), float(rot_deg), 0, 360, (120, 40, 180), 2)


backgrounds = []
for s in BG_SEEDS:
    rng = np.random.default_rng(s)
    backgrounds.append(_foliage_background(rng, W0, H0))

res = {}
for r in (11, 13, 15):
    for rot in (0, 45):
        rows, maxs = [], []
        for rep in range(6):
            img = backgrounds[rep].copy()
            draw_bud_fixed(img, 640, 480, r, rot)
            hit = containing(contours_of(img), 640, 480)
            pts = hit[0].reshape(-1, 2)
            maxs.append(int(pts[:, 0].max()) - 640)
            m = mask_of(img)
            rowpx = np.nonzero(m[480, 640:])[0]
            rows.append(int(rowpx.max()) if len(rowpx) else None)
            del img
        res[f"r{r}|rot{rot}"] = {"e_row_list": rows, "e_max_list": maxs,
                                 "e_row_median": float(np.median([x for x in rows if x is not None])),
                                 "e_max_median": float(np.median(maxs))}
        print(res[f"r{r}|rot{rot}"], flush=True)

bench = json.load(open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-22-gact-step-bench.json"))
cells = []
for key, c in bench["cells"].items():
    r = int(key.split("|")[0][1:]); mode = key.split("|")[1]
    rot = 0 if mode == "min" else 45
    e_row = res[f"r{r}|rot{rot}"]["e_row_median"]
    g_act_row = c["g"] + (r - e_row)
    cells.append({"cell": key, "g_act_row": g_act_row, "rate": c["merged_both_rate"]})
merged = [c["g_act_row"] for c in cells if c["rate"] == 1.0]
unmerged = [c["g_act_row"] for c in cells if c["rate"] == 0.0]
summary = {"max_merged_gact_row": max(merged), "min_unmerged_gact_row": min(unmerged),
           "step_unified": max(merged) < min(unmerged)}
print(json.dumps(summary, indent=2))
json.dump({"extent_row": res, "cells_gact_row": cells, "summary": summary},
          open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-22-gact-step-rowextent.json", "w"), indent=2, ensure_ascii=False)
