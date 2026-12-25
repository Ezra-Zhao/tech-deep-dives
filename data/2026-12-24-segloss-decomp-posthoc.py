"""Posthoc for 2026-12-24 segloss decomposition: set overlaps of seg_loss
across the 2x2 arms, and finer window diagnostics for AA seg_loss buds
(win counts r=1/2, nearest petal-pixel distance). Reads bench JSON for
headline numbers; recomputes sets from scenes (same code path as bench).
"""
import json, math, os, sys
import numpy as np
import cv2

REPO = "/home/hatch/workspace/github/Bloom-Counter"
sys.path.insert(0, REPO)
os.chdir(REPO)
WORK = "/tmp/bloom_segloss_bench"
from simulator.generate import generate_image
from detector.color_segmentation import ColorSegmentationDetector

ORIG = [(101, 30, 18), (202, 36, 20), (303, 28, 16), (404, 40, 22)]
S = 0.10
bench = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "2026-12-24-segloss-decomp-bench.json")))

def petal_mask(hsv, wide=False):
    if not wide:
        return ColorSegmentationDetector._petal_mask(hsv)
    pink = cv2.inRange(hsv, (117, 30, 30), (178, 255, 255))
    white = cv2.inRange(hsv, (0, 0, 150), (179, 90, 255))
    yellow = cv2.inRange(hsv, (10, 60, 60), (48, 255, 255))
    return cv2.bitwise_or(cv2.bitwise_or(pink, white), yellow)

def containing_area(mask, cx, cy):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        if cv2.pointPolygonTest(c, (float(cx), float(cy)), False) >= 0:
            return float(cv2.contourArea(c))
    return None

scenes = []
for seed, nb, nd in ORIG:
    p = os.path.join(WORK, f"scene_{seed}.jpg")
    truth = generate_image(p, nb, nd, seed=seed)
    scenes.append((seed, cv2.imread(p), truth["objects"]))

w, h = int(round(1280 * S)), int(round(960 * S))
arms = {"AA": (cv2.INTER_AREA, False), "AN": (cv2.INTER_NEAREST, False),
        "WA": (cv2.INTER_AREA, True), "WN": (cv2.INTER_NEAREST, True)}
seg_sets = {}
for name, (interp, wide) in arms.items():
    lost = set()
    for si, (seed, img, objs) in enumerate(scenes):
        small = cv2.resize(img, (w, h), interpolation=interp)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        raw = petal_mask(hsv, wide)
        for oi, o in enumerate(objs):
            if o["label"] != "bud":
                continue
            a = containing_area(raw, o["cx"] * S, o["cy"] * S)
            if a is None or a < 1:
                lost.add((si, oi))
    seg_sets[name] = lost

aa = seg_sets["AA"]
out = {"seg_counts": {k: len(v) for k, v in seg_sets.items()},
       "aa_total": len(aa),
       "recovered_by_AN_only": len(aa - seg_sets["AN"] - (aa - seg_sets["WA"])),
       "recovered_by_WA_only": len(aa - seg_sets["WA"] - (aa - seg_sets["AN"])),
       "recovered_by_both": len((aa - seg_sets["AN"]) & (aa - seg_sets["WA"])),
       "recovered_by_AN": len(aa - seg_sets["AN"]),
       "recovered_by_WA": len(aa - seg_sets["WA"]),
       "recovered_by_WN": len(aa - seg_sets["WN"]),
       "recovered_by_either_single": len((aa - seg_sets["AN"]) | (aa - seg_sets["WA"])),
       "still_lost_all": len(aa & seg_sets["AN"] & seg_sets["WA"] & seg_sets["WN"]),
       "wn_extra_beyond_union": len((aa - seg_sets["WN"]) - ((aa - seg_sets["AN"]) | (aa - seg_sets["WA"]))),
       "new_loss_AN_not_AA": len(seg_sets["AN"] - aa),
       "new_loss_WA_not_AA": len(seg_sets["WA"] - aa),
       "new_loss_WN_not_AA": len(seg_sets["WN"] - aa)}

# finer diagnostics on AA small images
diag = []
for si, (seed, img, objs) in enumerate(scenes):
    small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    raw = petal_mask(hsv, False)
    ys, xs = np.nonzero(raw)
    for oi, o in enumerate(objs):
        if (si, oi) not in aa:
            continue
        cx, cy = o["cx"] * S, o["cy"] * S
        def win(rad):
            x0, x1 = max(0, int(round(cx)) - rad), min(w, int(round(cx)) + rad + 1)
            y0, y1 = max(0, int(round(cy)) - rad), min(h, int(round(cy)) + rad + 1)
            return int((raw[y0:y1, x0:x1] > 0).sum())
        d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
        diag.append({"win_r1": win(1), "win_r2": win(2),
                     "nearest_petal_px": round(float(d.min()), 2) if len(d) else None,
                     "centre_pixel_hit": bool(raw[int(round(cy)), int(round(cx))] > 0)})
arr = lambda k: sorted(d[k] for d in diag)
out["diag_fine"] = {
    "n": len(diag),
    "win_r1_zero": int(sum(1 for d in diag if d["win_r1"] == 0)),
    "win_r1_median": float(np.median(arr("win_r1"))),
    "win_r2_median": float(np.median(arr("win_r2"))),
    "win_r2_min": int(min(arr("win_r2"))), "win_r2_max": int(max(arr("win_r2"))),
    "nearest_median": float(np.median(arr("nearest_petal_px"))),
    "nearest_max": float(max(arr("nearest_petal_px"))),
    "centre_pixel_hit": int(sum(1 for d in diag if d["centre_pixel_hit"])),
}
out["arms_from_bench"] = {k: {"attribution": v["attribution"], "clean": v["clean"], "cluttered": v["cluttered"]}
                          for k, v in bench["arms"].items()}
out["u_from_bench"] = bench["u_arms"]
out["diag_summary_from_bench"] = bench["diag_summary"]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "2026-12-24-segloss-decomp-posthoc.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
