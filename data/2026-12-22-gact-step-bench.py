"""Preregistered retest of the g_act step (2026-12-22).

Fixed-angle bud pairs (arm B geometry of 2026-12-15, verbatim drawing and
seed formula), r in {11,13,15}, rot in {0 (min), 45 (mid)}, rc=9,
per-side nominal gap g in {0..5} (G = 2*(9+g)), 24 reps per cell.
Plus alone along-axis half-extent references per (r, rot).

Design frozen in data/2026-12-22-gact-step-prereg.md.
Usage: python3 2026-12-22-gact-step-bench.py <repo> <out_json_abs>
"""
import json, math, os, sys
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2]
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)

from simulator.generate import _foliage_background, PINK_BUD
from detector.color_segmentation import ColorSegmentationDetector

W0, H0 = 1280, 960
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
PINK = (147, 20, 255)
BG_SEEDS = [7001, 7002, 7003, 7004, 7005, 7006]
REPS = 24
RC = 9


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def contours_of(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BASE_KERNEL, BASE_KERNEL))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c)) >= BASE_MIN]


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
log({"stage": "backgrounds", "n": len(backgrounds)})

R = {"detector": "color-segmentation-v0.1",
     "base_params": {"min_area": BASE_MIN, "bloom_area_min": BASE_BLOOM, "morph_kernel": BASE_KERNEL},
     "bg_seeds": BG_SEEDS, "reps": REPS, "rc": RC,
     "prereg": "data/2026-12-22-gact-step-prereg.md",
     "cells": {}, "extent_alone": {}}

for r in (11, 13, 15):
    for rot in (0, 45):
        exts, areas = [], []
        for rep in range(6):
            img = backgrounds[rep].copy()
            draw_bud_fixed(img, 640, 480, r, rot)
            hit = containing(contours_of(img), 640, 480)
            if hit:
                pts = hit[0].reshape(-1, 2)
                exts.append(int(pts[:, 0].max()) - 640)
                areas.append(round(hit[1], 1))
            del img
        R["extent_alone"][f"r{r}|rot{rot}"] = {"half_extent_x": exts, "areas": areas}
log({"stage": "extent_alone", "data": R["extent_alone"]})

for r in (11, 13, 15):
    for rot, mode in ((0, "min"), (45, "mid")):
        for g in (0, 1, 2, 3, 4, 5):
            G = 2 * (RC + g)
            d = 2 * r + G
            trials = []
            for rep in range(REPS):
                bg = backgrounds[rep % 6]
                rng = np.random.default_rng(71000 + rep * 131 + G * 7 + rot + r * 1000)
                jx = int(rng.integers(-60, 61)); jy = int(rng.integers(-60, 61))
                mx, my = 640 + jx, 480 + jy
                ax, ay = mx - d // 2, my
                bx, by = mx + (d - d // 2), my
                img = bg.copy()
                draw_bud_fixed(img, ax, ay, r, rot)
                draw_bud_fixed(img, bx, by, r, rot)
                cv2.circle(img, (mx, my), RC, PINK, -1)
                cnts = contours_of(img)
                ha = containing(cnts, ax, ay); hb = containing(cnts, bx, by)
                trials.append({"rep": rep, "merged_both": bool(ha and hb and ha[0] is hb[0])})
                del img
            n = len(trials)
            cell = {"n": n, "G": G, "g": g, "rot": rot, "mode": mode,
                    "merged_both_rate": round(sum(t["merged_both"] for t in trials) / n, 4),
                    "trials": trials}
            R["cells"][f"r{r}|{mode}|g={g}"] = cell
            log({"stage": "cell", "r": r, "mode": mode, "g": g, "mb": cell["merged_both_rate"]})

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
log({"stage": "DONE", "out": OUT})
