"""Hetero-angle hetero-side bridge combinations (2026-12-23).

Design frozen in data/2026-12-23-hetero-bridge-prereg.md.
Bud pair with independent fixed rotations (left, right) in
{(min,mid),(mid,min)}, r in {13,15}, rc=9, per-side nominal gap
g in {0..5}, 24 reps/cell. Outcomes per trial: merged_both,
left_bridge (one contour holds left centre and midpoint),
right_bridge (same for right centre).
Usage: python3 2026-12-23-hetero-bridge-bench.py <repo> <out_json_abs>
"""
import json, os, sys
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
ROT = {"min": 0, "mid": 45}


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
            return c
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
     "prereg": "data/2026-12-23-hetero-bridge-prereg.md",
     "cells": {}, "extent_alone": {}}

for r in (13, 15):
    for mode, rot in ROT.items():
        exts, areas = [], []
        for rep in range(6):
            img = backgrounds[rep].copy()
            draw_bud_fixed(img, 640, 480, r, rot)
            hit = containing(contours_of(img), 640, 480)
            if hit is not None:
                pts = hit.reshape(-1, 2)
                exts.append(int(pts[:, 0].max()) - 640)
                cnts = contours_of(img)
                for c, a in cnts:
                    if c is hit:
                        areas.append(round(a, 1))
            del img
        R["extent_alone"][f"r{r}|{mode}"] = {"half_extent_x": exts, "areas": areas}
log({"stage": "extent_alone", "data": R["extent_alone"]})

for r in (13, 15):
    for lmode, rmode in (("min", "mid"), ("mid", "min")):
        rotL, rotR = ROT[lmode], ROT[rmode]
        for g in (0, 1, 2, 3, 4, 5):
            G = 2 * (RC + g)
            d = 2 * r + G
            trials = []
            for rep in range(REPS):
                bg = backgrounds[rep % 6]
                rng = np.random.default_rng(71000 + rep * 131 + G * 7 + rotL + rotR + r * 1000)
                jx = int(rng.integers(-60, 61)); jy = int(rng.integers(-60, 61))
                mx, my = 640 + jx, 480 + jy
                ax, ay = mx - d // 2, my
                bx, by = mx + (d - d // 2), my
                img = bg.copy()
                draw_bud_fixed(img, ax, ay, r, rotL)
                draw_bud_fixed(img, bx, by, r, rotR)
                cv2.circle(img, (mx, my), RC, PINK, -1)
                cnts = contours_of(img)
                ha = containing(cnts, ax, ay); hb = containing(cnts, bx, by); hm = containing(cnts, mx, my)
                trials.append({
                    "rep": rep,
                    "merged_both": bool(ha is not None and hb is not None and ha is hb),
                    "left_bridge": bool(ha is not None and hm is not None and ha is hm),
                    "right_bridge": bool(hb is not None and hm is not None and hb is hm),
                })
                del img
            n = len(trials)
            cell = {"n": n, "G": G, "g": g, "rot_left": lmode, "rot_right": rmode,
                    "merged_both_rate": round(sum(t["merged_both"] for t in trials) / n, 4),
                    "left_bridge_rate": round(sum(t["left_bridge"] for t in trials) / n, 4),
                    "right_bridge_rate": round(sum(t["right_bridge"] for t in trials) / n, 4),
                    "trials": trials}
            key = f"r{r}|{lmode}-{rmode}|g={g}"
            R["cells"][key] = cell
            log({"stage": "cell", "cell": key, "mb": cell["merged_both_rate"],
                 "lb": cell["left_bridge_rate"], "rb": cell["right_bridge_rate"]})

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
log({"stage": "DONE", "out": OUT})
