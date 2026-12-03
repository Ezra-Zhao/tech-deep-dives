"""Green-bridge double-kill bench (2026-12-02).

A leaf-green disc placed at the midpoint of a same-type flower pair:
unlike the same-colour bridge (2026-11-16, merging), the green disc adds
nothing to the petal mask and only bites both hosts. Measures pair
outcomes (both correct / one lost / both lost / migrated), shared-contour
rate, area ratios and end-to-end TP/FP/FN over gap G and disc radius rc,
for bud pairs (r=15) and bloom pairs (r=38).
Design frozen in data/2026-12-02-green-bridge-prereg.md.
Usage: python3 bench.py <repo> <out_json_abs>
"""
import json, math, sys, os
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2]
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO); os.chdir(REPO)
from simulator.generate import _foliage_background, _draw_bloom, _draw_bud, LEAF_BASE
from detector.color_segmentation import ColorSegmentationDetector

W0, H0 = 1280, 960
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
GREEN = LEAF_BASE
PAIRS = {"bud": 15, "bloom": 38}
GS = [0, 8, 16, 24, 32, 40, 48]
RCS = [18, 30, 42]
BG_SEEDS = [7001, 7002, 7003, 7004, 7005, 7006]
DIRS = [(1,0),(0,1),(1,1),(1,-1)]

def log(o):
    with open(PROG, "a") as f: f.write(json.dumps(o, ensure_ascii=False)+"\n")
    print(json.dumps(o, ensure_ascii=False), flush=True)

def mask_and_contours(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    m = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BASE_KERNEL, BASE_KERNEL))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ker)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return m, [(c, float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c)) >= BASE_MIN]

def containing(contours, x, y):
    for c, a in contours:
        if cv2.pointPolygonTest(c, (float(x), float(y)), False) >= 0: return (c, a)
    return None

def host_fragments(contours, cx, cy, r):
    frags = []
    for idx, (c, a) in enumerate(contours):
        pts = c.reshape(-1, 2)
        dmin = float(np.min(np.hypot(pts[:,0]-cx, pts[:,1]-cy)))
        inside = cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0
        if dmin <= r+4 or inside: frags.append((idx, a))
    return sorted(frags, key=lambda t: -t[1])

def label_of(area): return "bloom" if area >= BASE_BLOOM else "bud"

_solid = np.zeros((60,60,3), dtype=np.uint8); _solid[:] = GREEN
_pm = ColorSegmentationDetector._petal_mask(cv2.cvtColor(_solid, cv2.COLOR_BGR2HSV))
assert int(np.count_nonzero(_pm)) == 0
log({"stage":"green_mask_assertion","mask_px":0})

backgrounds = []
for s in BG_SEEDS:
    rng = np.random.default_rng(s)
    backgrounds.append(_foliage_background(rng, W0, H0))
det = ColorSegmentationDetector()

alone = {}
for label, r in PAIRS.items():
    areas = []
    for bi, bg in enumerate(backgrounds):
        img = bg.copy(); rng = np.random.default_rng(9000+bi)
        (_draw_bloom if label=="bloom" else _draw_bud)(img, rng, 640, 480, r)
        m, cnts = mask_and_contours(img)
        hit = containing(cnts, 640, 480)
        areas.append(round(hit[1],1) if hit else None)
        del img
    alone[label] = {"areas": areas, "area_median": round(float(np.median([a for a in areas if a])),1)}
green_alone = {}
for rc in RCS:
    ncs = []
    for bg in backgrounds:
        img = bg.copy(); cv2.circle(img, (640,480), rc, GREEN, -1)
        m, cnts = mask_and_contours(img); ncs.append(len(cnts)); del img
    green_alone[str(rc)] = {"n_contours_ge120": ncs}
log({"stage":"alone","alone":alone,"green_alone":green_alone})

R = {"detector":"color-segmentation-v0.1","base_params":{"min_area":BASE_MIN,"bloom_area_min":BASE_BLOOM,"morph_kernel":BASE_KERNEL},
     "pairs":PAIRS,"Gs":GS,"rcs":RCS,"bg_seeds":BG_SEEDS,"green_bgr":list(GREEN),
     "prereg":"data/2026-12-02-green-bridge-prereg.md","alone":alone,"green_alone":green_alone,"trials":[]}

for label, r in PAIRS.items():
    truth_label = label
    for G in GS:
        d = 2*r + G
        for rc in RCS:
            for rep, bg in enumerate(backgrounds):
                rng = np.random.default_rng(20000 + rep*131 + G*17 + rc*7 + (0 if label=="bud" else 5000))
                dx, dy = DIRS[rep % len(DIRS)]
                norm = math.hypot(dx, dy); ux, uy = dx/norm, dy/norm
                jx = int(rng.integers(-60, 61)); jy = int(rng.integers(-60, 61))
                mx, my = 640+jx, 480+jy
                x1, y1 = int(round(mx - ux*d/2)), int(round(my - uy*d/2))
                x2, y2 = int(round(mx + ux*d/2)), int(round(my + uy*d/2))
                img = bg.copy()
                draw = _draw_bloom if label=="bloom" else _draw_bud
                draw(img, rng, x1, y1, r)
                draw(img, rng, x2, y2, r)
                cv2.circle(img, (mx, my), rc, GREEN, -1)
                m, cnts = mask_and_contours(img)
                hosts = []
                frag_sets = []
                for (cx, cy) in [(x1,y1),(x2,y2)]:
                    frags = host_fragments(cnts, cx, cy, r)
                    frag_sets.append(set(i for i,_ in frags))
                    if not frags:
                        hosts.append({"outcome":"lost","max_area":None,"area_ratio":None,"n_frag":0})
                    else:
                        ma = frags[0][1]
                        lab = label_of(ma)
                        hosts.append({"outcome":"correct" if lab==truth_label else "migrated",
                                      "max_area":round(ma,1),
                                      "area_ratio":round(ma/alone[label]["area_median"],3),
                                      "n_frag":len(frags)})
                shared = 1 if (frag_sets[0] & frag_sets[1]) else 0
                dets = det.detect(img)
                truths = [{"label":truth_label,"cx":x1,"cy":y1,"r":r},{"label":truth_label,"cx":x2,"cy":y2,"r":r}]
                used = set(); tp = 0
                for t in truths:
                    best = None
                    for di, dd in enumerate(dets):
                        if di in used or dd.label != t["label"]: continue
                        dist = math.hypot(dd.cx-t["cx"], dd.cy-t["cy"])
                        if dist <= max(38.0, r*1.1) and (best is None or dist < best[0]): best = (dist, di)
                    if best: used.add(best[1]); tp += 1
                fp = len(dets)-tp; fn = 2-tp
                outs = [h["outcome"] for h in hosts]
                if outs == ["correct","correct"]: pair_out = "both_correct"
                elif outs.count("lost") == 2: pair_out = "both_lost"
                elif outs.count("lost") == 1: pair_out = "one_lost"
                else: pair_out = "any_migrated"
                trial = {"pair":label,"r":r,"G":G,"rc":rc,"rep":rep,"dc_pair":d/2,
                         "hosts":hosts,"shared_contour":shared,"pair_outcome":pair_out,
                         "tp":tp,"fp":fp,"fn":fn}
                R["trials"].append(trial)
                log({"stage":"trial", **trial})
                del img
    log({"stage":"pair_done","pair":label})

with open(OUT,"w") as f: json.dump(R,f,ensure_ascii=False,indent=1)
log({"stage":"done","n_trials":len(R["trials"])})
