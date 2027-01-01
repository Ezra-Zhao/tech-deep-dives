"""Merged-area sum-deviation bench (2026-12-31).

Fulfils the 2026-12-14 open problem (pool item 46): for fully merged
bud pairs, decompose A_merged - (A_budA + A_budB + A_bridge_alone)
into overlap deduction, closing-fill interaction and opening
interaction, in exact pixel accounting, plus the contourArea version.

Design frozen in data/2026-12-31-zero-line-plane-prereg.md.
Usage: python3 2026-12-31-zero-line-plane-bench.py <repo> <out_json_abs>
"""
import json, math, sys, os
import numpy as np
import cv2

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2]
PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO)
os.chdir(REPO)

from simulator.generate import _foliage_background, _draw_bud
from detector.color_segmentation import ColorSegmentationDetector

W0, H0 = 1280, 960
BASE_MIN, BASE_BLOOM, BASE_KERNEL = 120, 900, 7
PINK = (147, 20, 255)
RS = [11, 12, 13, 14]
RCS = list(range(6, 19))
GS = [4, 8, 12, 16, 20, 24, 28, 32, 36, 40]
BG_SEEDS = [7001, 7002, 7003, 7004, 7005, 7006]
ANGLES = [0.0, math.pi / 2, math.pi / 4, -math.pi / 4, math.pi / 6, -math.pi / 3]


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def stages(image):
    """Return raw/close/open pixel counts, raw mask, and >=120 contours of open mask."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    raw = ColorSegmentationDetector._petal_mask(hsv)
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BASE_KERNEL, BASE_KERNEL))
    closed = cv2.morphologyEx(raw, cv2.MORPH_CLOSE, ker)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, ker)
    cnts, _ = cv2.findContours(opened, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cl = [(c, float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c)) >= BASE_MIN]
    return {"raw_px": int((raw > 0).sum()), "close_px": int((closed > 0).sum()),
            "open_px": int((opened > 0).sum()), "raw_mask": raw, "contours": cl}


def containing(contours, x, y):
    for c, a in contours:
        if cv2.pointPolygonTest(c, (float(x), float(y)), False) >= 0:
            return (c, a)
    return None


backgrounds = []
for s in BG_SEEDS:
    rng = np.random.default_rng(s)
    backgrounds.append(_foliage_background(rng, W0, H0))
log({"stage": "backgrounds", "n": len(backgrounds)})

R = {"detector": "color-segmentation-v0.1",
     "base_params": {"min_area": BASE_MIN, "bloom_area_min": BASE_BLOOM, "morph_kernel": BASE_KERNEL},
     "radii": RS, "rcs": RCS, "gaps": GS, "bg_seeds": BG_SEEDS,
     "prereg": "data/2026-12-31-zero-line-plane-prereg.md",
     "trials": []}

for r in RS:
    for G in GS:
        d = 2 * r + G
        for rep in range(6):
            bg = backgrounds[rep]
            ang = ANGLES[rep]
            rng_j = np.random.default_rng(77000 + rep * 131 + G * 7)
            jx = int(rng_j.integers(-60, 61)); jy = int(rng_j.integers(-60, 61))
            mx, my = 640 + jx, 480 + jy
            ax = int(round(mx - (d / 2) * math.cos(ang))); ay = int(round(my - (d / 2) * math.sin(ang)))
            bx = int(round(mx + (d / 2) * math.cos(ang))); by = int(round(my + (d / 2) * math.sin(ang)))

            # ---- alone renders (rc-independent) ----
            alone = {}
            for name, draw in (
                ("A", lambda img, rng: _draw_bud(img, rng, ax, ay, r)),
                ("B", lambda img, rng: _draw_bud(img, rng, bx, by, r)),
            ):
                img = bg.copy()
                rng = np.random.default_rng(91000 + rep * 17 + (0 if name == "A" else 500))
                draw(img, rng)
                st = stages(img)
                hit = containing(st["contours"], ax if name == "A" else bx, ay if name == "A" else by)
                alone[name] = {"raw_px": st["raw_px"], "close_px": st["close_px"], "open_px": st["open_px"],
                               "area_c": round(hit[1], 1) if hit else None, "raw_mask": st["raw_mask"]}
                del img
            for rc in RCS:
                # bridge alone
                img = bg.copy()
                cv2.circle(img, (mx, my), rc, PINK, -1)
                stb = stages(img)
                hitb = containing(stb["contours"], mx, my)
                bridge = {"raw_px": stb["raw_px"], "close_px": stb["close_px"], "open_px": stb["open_px"],
                          "area_c": round(hitb[1], 1) if hitb else None, "raw_mask": stb["raw_mask"]}
                del img
                # combined
                img = bg.copy()
                rng = np.random.default_rng(91000 + rep * 17)
                _draw_bud(img, rng, ax, ay, r)
                rng2 = np.random.default_rng(91000 + rep * 17 + 500)
                _draw_bud(img, rng2, bx, by, r)
                cv2.circle(img, (mx, my), rc, PINK, -1)
                stc = stages(img)
                ha = containing(stc["contours"], ax, ay)
                hb = containing(stc["contours"], bx, by)
                merged_both = bool(ha and hb and ha[0] is hb[0])
                overlap_and = int((((alone["A"]["raw_mask"] > 0) & (bridge["raw_mask"] > 0)).sum()
                                   + ((alone["B"]["raw_mask"] > 0) & (bridge["raw_mask"] > 0)).sum()))
                r_sum = alone["A"]["raw_px"] + alone["B"]["raw_px"] + bridge["raw_px"]
                overlap = r_sum - stc["raw_px"]
                cd = lambda s: s["close_px"] - s["raw_px"]
                od = lambda s: s["open_px"] - s["close_px"]
                close_int = cd(stc) - (cd(alone["A"]) + cd(alone["B"]) + cd(bridge))
                open_int = od(stc) - (od(alone["A"]) + od(alone["B"]) + od(bridge))
                s_px = alone["A"]["open_px"] + alone["B"]["open_px"] + bridge["open_px"]
                d_px = stc["open_px"] - s_px
                resid = d_px - (-overlap + close_int + open_int)
                s_c = None
                if alone["A"]["area_c"] is not None and alone["B"]["area_c"] is not None and bridge["area_c"] is not None:
                    s_c = round(alone["A"]["area_c"] + alone["B"]["area_c"] + bridge["area_c"], 1)
                a_merged = round(ha[1], 1) if merged_both else None
                R["trials"].append({
                    "r": r, "G": G, "rc": rc, "rep": rep,
                    "merged_both": merged_both,
                    "a_merged_c": a_merged,
                    "s_c": s_c,
                    "d_c": round(a_merged - s_c, 1) if (a_merged is not None and s_c is not None) else None,
                    "d_px": d_px, "overlap": overlap, "overlap_and": overlap_and,
                    "close_int": close_int, "open_int": open_int, "resid": resid,
                    "comb_open_px": stc["open_px"], "s_px": s_px,
                    "alone_a_c": alone["A"]["area_c"], "alone_b_c": alone["B"]["area_c"],
                    "bridge_c": bridge["area_c"]})
            log({"stage": "cell-done", "r": r, "G": G, "rep": rep})

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
log({"stage": "DONE", "out": OUT, "n_trials": len(R["trials"])})
