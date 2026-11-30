"""Posthoc for 2026-11-27 multitier calibration bench. All quantities per prereg."""
import json, math
import numpy as np

BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
B = json.load(open(f"{BASE}/2026-11-27-multitier-calibration-bench.json"))
CAL = [1.0, 0.8, 0.65, 0.5, 0.4]
KEYS = ["m7", "m3", "raw"]
HEALTH = [0.65, 0.4, 0.35]
MAIN = [0.65, 0.4, 0.35, 0.30, 0.28, 0.25, 0.22]

def shat(um, ref): return math.sqrt(um / ref) if um and ref else None

out = {"pools": {}}
for pool, pd in B["pools"].items():
    pts = {p["s"]: p for p in pd["pooled_points"]}
    P = {"scenes": pd["scenes"], "implied_refs": {}, "devs": {}, "flags": {}, "refs_by_scheme": {}, "bands": {}}
    for k in KEYS:
        refs = {str(c): round(pts[c][f"upper_med_{k}"] / c**2, 1) for c in CAL}
        P["implied_refs"][k] = refs
        devs, flags = {}, {}
        for c in CAL:
            others = [refs[str(o)] for o in CAL if o != c]
            dev = refs[str(c)] / float(np.median(others)) - 1.0
            devs[str(c)] = round(dev, 4)
            flags[str(c)] = bool(abs(dev) > 0.10)
        P["devs"][k] = devs; P["flags"][k] = flags
        keep = [refs[str(c)] for c in CAL if not flags[str(c)]]
        # Post-hoc variant (labelled as such, NOT the frozen rule): iterative peeling.
        remaining = list(CAL); iter_flags = []
        while True:
            worst, worst_dev = None, 0.0
            for c in remaining:
                others = [refs[str(o)] for o in remaining if o != c]
                if not others: break
                d = refs[str(c)] / float(np.median(others)) - 1.0
                if abs(d) > abs(worst_dev): worst, worst_dev = c, d
            if worst is not None and abs(worst_dev) > 0.10 and len(remaining) > 2:
                iter_flags.append(worst); remaining.remove(worst)
            else: break
        P.setdefault("flags_iter", {})[k] = {str(c): (c in iter_flags) for c in CAL}
        keep_iter = [refs[str(c)] for c in remaining]
        schemes = {
            "a_s05": refs["0.5"],
            "b_s08": refs["0.8"],
            "c_median5": round(float(np.median(list(refs.values()))), 1),
            "d_xcheck": round(float(np.median(keep)), 1) if keep else None,
            "d2_iterxcheck": round(float(np.median(keep_iter)), 1) if keep_iter else None,
            "mean5": round(float(np.mean(list(refs.values()))), 1),
        }
        P["refs_by_scheme"][k] = schemes
        bands = {}
        for sname, ref in schemes.items():
            if ref is None: continue
            errs = {}
            for s in MAIN:
                sh = shat(pts[s][f"upper_med_{k}"], ref)
                errs[str(s)] = round(sh / s - 1.0, 4) if sh else None
            bands[sname] = {
                "errs_main": errs,
                "health_bias": round(float(np.mean([errs[str(s)] for s in HEALTH])), 4),
                "health_mae": round(float(np.mean([abs(errs[str(s)]) for s in HEALTH])), 4),
                "main_mae": round(float(np.mean([abs(v) for v in errs.values()])), 4),
                "main_bad": int(sum(1 for v in errs.values() if abs(v) > 0.10)),
            }
        P["bands"][k] = bands
    # MED3 per scheme (all three estimators recalibrated with same scheme)
    med = {}
    for sname in ("a_s05", "b_s08", "c_median5", "d2_iterxcheck"):
        errs = {}
        for s in MAIN:
            vals = [shat(pts[s][f"upper_med_{k}"], P["refs_by_scheme"][k][sname]) for k in KEYS]
            m = float(np.median(vals))
            errs[str(s)] = round(m / s - 1.0, 4)
        med[sname] = {"errs_main": errs,
                      "health_mae": round(float(np.mean([abs(errs[str(s)]) for s in HEALTH])), 4),
                      "main_bad": int(sum(1 for v in errs.values() if abs(v) > 0.10))}
    P["med3"] = med
    # s=1.0 and s=0.8 raw readings under old refs for context
    P["context"] = {str(s): {k: pts[s][f"err_old_{k}"] for k in KEYS} for s in (1.0, 0.8)}
    out["pools"][pool] = P

json.dump(out, open(f"{BASE}/2026-11-27-multitier-calibration-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
