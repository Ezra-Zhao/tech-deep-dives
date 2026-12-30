"""Convex-deficit recheck of the closing-fill mechanism (2026-12-29).

Pool item 53: independently verify the 2026-12-21 post-hoc explanation
("a bigger bridge fills the neck itself, leaving less for closing") by
measuring convex-hull deficit and neck concavity geometry of the
combined mask, and reconciling close_int against deficit change
cell by cell. Bench geometry/seeds identical to 2026-12-21 bench.
Usage: python3 2026-12-29-convex-deficit-bench.py <repo> <out_json_abs>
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
RCS = [6, 8, 10, 12, 14, 16, 18]
GS = [8, 16, 24]
BG_SEEDS = [7001, 7002, 7003, 7004, 7005, 7006]
ANGLES = [0.0, math.pi / 2, math.pi / 4, -math.pi / 4, math.pi / 6, -math.pi / 3]
KER = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (BASE_KERNEL, BASE_KERNEL))


def log(obj):
    with open(PROG, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    print(json.dumps(obj, ensure_ascii=False), flush=True)


def hull_mask(mask):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None, 0
    pts = np.vstack([c.reshape(-1, 2) for c in cnts])
    hull = cv2.convexHull(pts.reshape(-1, 1, 2))
    hm = np.zeros_like(mask)
    cv2.drawContours(hm, [hull], -1, 255, -1)
    return hm, int((hm > 0).sum())


def deficit(mask):
    hm, hp = hull_mask(mask)
    if hm is None:
        return None, None
    return hp - int((mask > 0).sum()), hm


def stage_masks(image):
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    raw = ColorSegmentationDetector._petal_mask(hsv)
    closed = cv2.morphologyEx(raw, cv2.MORPH_CLOSE, KER)
    opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, KER)
    return raw, closed, opened


def contours_ge(mask, min_area=BASE_MIN):
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return [(c, float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c)) >= min_area]


def containing(contours, x, y):
    for c, a in contours:
        if cv2.pointPolygonTest(c, (float(x), float(y)), False) >= 0:
            return (c, a)
    return None


def neck_geometry(raw_mask):
    """convexityDefects of the largest raw contour; only when 1 component."""
    ncomp = cv2.connectedComponents((raw_mask > 0).astype(np.uint8))[0] - 1
    out = {"ncomp_raw": int(ncomp), "n_def": None, "sum_depth": None, "max_depth": None}
    if ncomp != 1:
        return out
    cnts, _ = cv2.findContours(raw_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return out
    c = max(cnts, key=cv2.contourArea)
    hull_idx = cv2.convexHull(c, returnPoints=False)
    if hull_idx is None or len(hull_idx) < 3 or len(c) < 3:
        return out
    try:
        defs = cv2.convexityDefects(c, hull_idx)
    except cv2.error:
        return out
    if defs is None:
        out.update({"n_def": 0, "sum_depth": 0.0, "max_depth": 0.0})
        return out
    depths = [float(row[3]) / 256.0 for row in defs.reshape(-1, 4)]
    out.update({"n_def": len(depths), "sum_depth": round(sum(depths), 2),
                "max_depth": round(max(depths), 2)})
    return out


backgrounds = []
for s in BG_SEEDS:
    rng = np.random.default_rng(s)
    backgrounds.append(_foliage_background(rng, W0, H0))
log({"stage": "backgrounds", "n": len(backgrounds)})

R = {"detector": "color-segmentation-v0.1",
     "base_params": {"min_area": BASE_MIN, "bloom_area_min": BASE_BLOOM, "morph_kernel": BASE_KERNEL},
     "radii": RS, "rcs": RCS, "gaps": GS, "bg_seeds": BG_SEEDS,
     "prereg": "data/2026-12-29-convex-deficit-prereg.md",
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

            alone = {}
            for name, (px, py) in (("A", (ax, ay)), ("B", (bx, by))):
                img = bg.copy()
                rng = np.random.default_rng(91000 + rep * 17 + (0 if name == "A" else 500))
                _draw_bud(img, rng, px, py, r)
                raw, closed, opened = stage_masks(img)
                def_raw, _ = deficit(raw)
                alone[name] = {"raw_px": int((raw > 0).sum()), "close_px": int((closed > 0).sum()),
                               "open_px": int((opened > 0).sum()), "deficit_raw": def_raw,
                               "raw_mask": raw}
                del img
            for rc in RCS:
                img = bg.copy()
                cv2.circle(img, (mx, my), rc, PINK, -1)
                braw, bclosed, bopened = stage_masks(img)
                bdef_raw, _ = deficit(braw)
                bridge = {"raw_px": int((braw > 0).sum()), "close_px": int((bclosed > 0).sum()),
                          "open_px": int((bopened > 0).sum()), "deficit_raw": bdef_raw}
                del img

                img = bg.copy()
                rng = np.random.default_rng(91000 + rep * 17)
                _draw_bud(img, rng, ax, ay, r)
                rng2 = np.random.default_rng(91000 + rep * 17 + 500)
                _draw_bud(img, rng2, bx, by, r)
                cv2.circle(img, (mx, my), rc, PINK, -1)
                raw, closed, opened = stage_masks(img)
                del img
                cnts = contours_ge(opened)
                ha = containing(cnts, ax, ay); hb = containing(cnts, bx, by)
                merged_both = bool(ha and hb and ha[0] is hb[0])

                def_raw, hull_raw = deficit(raw)
                def_close, hull_close = deficit(closed)
                def_open, _ = deficit(opened)
                added = (closed > 0) & (raw == 0)
                n_added = int(added.sum())
                added_in_hull = int((added & (hull_raw > 0)).sum()) if hull_raw is not None else 0
                removed_open = (closed > 0) & (opened == 0)
                n_removed = int(removed_open.sum())
                deficit_zone_close = (hull_close > 0) & (closed == 0) if hull_close is not None else None
                removed_in_def = int((removed_open & deficit_zone_close).sum()) if deficit_zone_close is not None else 0

                r_sum = alone["A"]["raw_px"] + alone["B"]["raw_px"] + bridge["raw_px"]
                overlap = r_sum - int((raw > 0).sum())
                cd = lambda rp, cp: cp - rp
                cd_comb = cd(int((raw > 0).sum()), int((closed > 0).sum()))
                cd_alone = (cd(alone["A"]["raw_px"], alone["A"]["close_px"])
                            + cd(alone["B"]["raw_px"], alone["B"]["close_px"])
                            + cd(bridge["raw_px"], bridge["close_px"]))
                od_comb = int((opened > 0).sum()) - int((closed > 0).sum())
                od_alone = ((alone["A"]["open_px"] - alone["A"]["close_px"])
                            + (alone["B"]["open_px"] - alone["B"]["close_px"])
                            + (bridge["open_px"] - bridge["close_px"]))
                close_int = cd_comb - cd_alone
                open_int = od_comb - od_alone
                neck = neck_geometry(raw)
                # --- exploratory (post-hoc, NOT preregistered): neck-corridor deficit.
                # Zone: points whose projection on the A-B segment lies between the
                # two centres and whose perpendicular distance to the segment is
                # <= rc + 7. Deficit pixels of the combined mask inside this zone
                # are the neck-local share of the global convex deficit.
                def neck_deficit(mask_stage, hull_stage):
                    if hull_stage is None:
                        return None
                    defset = (hull_stage > 0) & (mask_stage == 0)
                    ys, xs = np.nonzero(defset)
                    if len(xs) == 0:
                        return 0
                    vx, vy = float(bx - ax), float(by - ay)
                    L2 = vx * vx + vy * vy
                    t = ((xs - ax) * vx + (ys - ay) * vy) / L2
                    px = ax + t * vx; py = ay + t * vy
                    perp = np.hypot(xs - px, ys - py)
                    zone = (t >= 0.0) & (t <= 1.0) & (perp <= rc + 7)
                    return int(zone.sum())
                nd_raw = neck_deficit(raw, hull_raw)
                nd_close = neck_deficit(closed, hull_close)
                alone_def_sum = alone["A"]["deficit_raw"] + alone["B"]["deficit_raw"] + bridge["deficit_raw"]
                R["trials"].append({
                    "r": r, "G": G, "rc": rc, "rep": rep, "merged_both": merged_both,
                    "overlap": int(overlap), "close_int": int(close_int), "open_int": int(open_int),
                    "cd_comb": int(cd_comb), "cd_alone": int(cd_alone),
                    "deficit_raw": def_raw, "deficit_close": def_close, "deficit_open": def_open,
                    "deficit_drop": (def_raw - def_close) if def_raw is not None else None,
                    "alone_def_sum": alone_def_sum,
                    "deficit_ratio": round(def_raw / alone_def_sum, 3) if alone_def_sum else None,
                    "n_added_close": n_added,
                    "added_in_hull_frac": round(added_in_hull / n_added, 4) if n_added else None,
                    "n_removed_open": n_removed,
                    "removed_in_deficit_frac": round(removed_in_def / n_removed, 4) if n_removed else None,
                    "neck_deficit_raw": nd_raw, "neck_deficit_close": nd_close,
                    "neck_drop": (nd_raw - nd_close) if (nd_raw is not None and nd_close is not None) else None,
                    **neck})
            log({"stage": "cell-done", "r": r, "G": G, "rep": rep})

with open(OUT, "w") as f:
    json.dump(R, f, indent=2, ensure_ascii=False)
log({"stage": "DONE", "out": OUT, "n_trials": len(R["trials"])})
