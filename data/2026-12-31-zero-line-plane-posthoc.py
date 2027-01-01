"""Posthoc for 2026-12-31 zero-line plane scan. All numbers recomputed
from the raw bench json; published 2026-12-21 values are typed in as
replication targets (from the published article text)."""
import json, sys
import numpy as np
from collections import defaultdict

bench = json.load(open(sys.argv[1]))
gdist = json.load(open(sys.argv[2]))
T = bench["trials"]
out = {}

out["n_trials"] = len(T)
out["resid_all_zero"] = all(abs(t["resid"]) <= 1 for t in T)
out["resid_max_abs"] = int(max(abs(t["resid"]) for t in T))
M = [t for t in T if t["merged_both"]]
out["n_merged"] = len(M)
out["merged_rate"] = len(M) / len(T)

def med(v):
    return float(np.median(v)) if v else None

# merged rate per G
out["merged_rate_by_G"] = {}
for G in sorted(set(t["G"] for t in T)):
    sub = [t for t in T if t["G"] == G]
    out["merged_rate_by_G"][str(G)] = {"n": len(sub), "merged": sum(t["merged_both"] for t in sub),
                                       "rate": sum(t["merged_both"] for t in sub) / len(sub)}

# D_c median matrix per (G, rc), merged only, contour available
mat = {}
for G in sorted(set(t["G"] for t in M)):
    row = {}
    for rc in sorted(set(t["rc"] for t in M)):
        v = [t["d_c"] for t in M if t["G"] == G and t["rc"] == rc and t["d_c"] is not None]
        row[str(rc)] = {"n": len(v), "median": med(v)}
    mat[str(G)] = row
out["dc_median_matrix"] = mat

# zero line per G: sign changes + interpolated crossing of median sequence
def zero_line(G):
    rcs = sorted(set(t["rc"] for t in M))
    seq = [(rc, mat[str(G)][str(rc)]["median"]) for rc in rcs]
    seq = [(rc, m) for rc, m in seq if m is not None]
    changes = []
    for (r1, m1), (r2, m2) in zip(seq, seq[1:]):
        if m1 == 0:
            changes.append(float(r1))
        elif m1 * m2 < 0:
            changes.append(r1 + (r2 - r1) * m1 / (m1 - m2))
    return {"seq": seq, "crossings_interp": changes, "n_sign_changes": len(changes),
            "all_pos": all(m > 0 for _, m in seq), "all_neg": all(m < 0 for _, m in seq)}
out["zero_line"] = {str(G): zero_line(G) for G in sorted(set(t["G"] for t in M))}

# three accounts by rc (merged, pooled)
out["accounts_by_rc"] = {}
for rc in sorted(set(t["rc"] for t in M)):
    sub = [t for t in M if t["rc"] == rc]
    out["accounts_by_rc"][str(rc)] = {
        "n": len(sub), "overlap_med": med([t["overlap"] for t in sub]),
        "close_med": med([t["close_int"] for t in sub]),
        "open_med": med([t["open_int"] for t in sub]),
        "d_px_med": med([t["d_px"] for t in sub]),
        "d_c_med": med([t["d_c"] for t in sub if t["d_c"] is not None]),
        "abs_dc_med": med([abs(t["d_c"]) for t in sub if t["d_c"] is not None])}
out["accounts_by_G"] = {}
for G in sorted(set(t["G"] for t in M)):
    sub = [t for t in M if t["G"] == G]
    out["accounts_by_G"][str(G)] = {
        "n": len(sub), "overlap_med": med([t["overlap"] for t in sub]),
        "close_med": med([t["close_int"] for t in sub]),
        "d_c_med": med([t["d_c"] for t in sub if t["d_c"] is not None]),
        "abs_dc_med": med([abs(t["d_c"]) for t in sub if t["d_c"] is not None])}

# pooled stats
dc = [t["d_c"] for t in M if t["d_c"] is not None]
out["pooled"] = {"dc_median": med(dc), "dc_mean": float(np.mean(dc)),
                 "abs_dc_median": med([abs(x) for x in dc]),
                 "abs_dc_p90": float(np.percentile([abs(x) for x in dc], 90)),
                 "dc_pos_share": float(np.mean([x > 0 for x in dc])),
                 "shares_abs_mean": {
                     "overlap": float(np.mean([abs(t["overlap"]) for t in M])) / float(np.mean([abs(t["overlap"]) for t in M]) + np.mean([abs(t["close_int"]) for t in M]) + np.mean([abs(t["open_int"]) for t in M])),
                     "close": float(np.mean([abs(t["close_int"]) for t in M])) / float(np.mean([abs(t["overlap"]) for t in M]) + np.mean([abs(t["close_int"]) for t in M]) + np.mean([abs(t["open_int"]) for t in M])),
                     "open": float(np.mean([abs(t["open_int"]) for t in M])) / float(np.mean([abs(t["overlap"]) for t in M]) + np.mean([abs(t["close_int"]) for t in M]) + np.mean([abs(t["open_int"]) for t in M]))}}

# replication subgrid: G in {8,16,24}, rc in {6,8,10,12,14,16,18}
sub = [t for t in M if t["G"] in (8, 16, 24) and t["rc"] in (6, 8, 10, 12, 14, 16, 18)]
rep = {"n_merged_sub": len(sub)}
for G in (8, 16, 24):
    s2 = [t for t in sub if t["G"] == G]
    rep[f"G{G}_dc_med"] = med([t["d_c"] for t in s2 if t["d_c"] is not None])
    rep[f"G{G}_dpx_med"] = med([t["d_px"] for t in s2])
for rc in (8, 10, 12, 14, 16, 18):
    s2 = [t for t in sub if t["rc"] == rc]
    rep[f"rc{rc}_absdc_med"] = med([abs(t["d_c"]) for t in s2 if t["d_c"] is not None])
    rep[f"rc{rc}_dc_med"] = med([t["d_c"] for t in s2 if t["d_c"] is not None])
rep["pooled_dc_med"] = med([t["d_c"] for t in sub if t["d_c"] is not None])
rep["pooled_dpx_med"] = med([t["d_px"] for t in sub])
rep["bridge_alone_med"] = {str(rc): med([t["bridge_c"] for t in sub if t["rc"] == rc and t["bridge_c"] is not None]) for rc in (8, 10, 12, 14, 16, 18)}
published = {"G8_dc_med": -117.5, "G16_dc_med": -13.2, "G24_dc_med": 42.2,
             "G8_dpx_med": -113.0, "G16_dpx_med": -29.0, "G24_dpx_med": 23.5,
             "rc8_absdc_med": 37.0, "rc10_absdc_med": 48.2, "rc12_absdc_med": 50.5,
             "rc14_absdc_med": 73.2, "rc16_absdc_med": 113.0, "rc18_absdc_med": 167.0,
             "pooled_dc_med": -18.8, "pooled_dpx_med": -33.0,
             "bridge8": 172.0, "bridge10": 286.0, "bridge12": 406.0, "bridge14": 572.0, "bridge16": 750.0, "bridge18": 952.0}
checks = {}
for k, v in published.items():
    if k.startswith("bridge"):
        got = rep["bridge_alone_med"][k.replace("bridge", "")]
    else:
        got = rep[k]
    checks[k] = {"published": v, "got": got, "match": (got is not None and abs(got - v) < 0.051)}
rep["checks"] = checks
rep["all_match"] = all(c["match"] for c in checks.values())
out["replication"] = rep

# weighted vs unweighted (G in 8..40 band only for fairness)
w = {int(k): v for k, v in gdist["weights_band_conditional"].items()}
band = [t for t in M if t["d_c"] is not None and t["G"] in w]
def wquantile(vals, ws, q):
    idx = np.argsort(vals); v = np.array(vals)[idx]; ww = np.array(ws)[idx]
    cw = np.cumsum(ww); cw = cw / cw[-1]
    return float(v[np.searchsorted(cw, q)])
vals = [t["d_c"] for t in band]; ws = [w[t["G"]] for t in band]
out["weighted"] = {
    "n": len(band),
    "w_dc_median": wquantile(vals, ws, 0.5), "w_dc_mean": float(np.average(vals, weights=ws)),
    "w_abs_dc_median": wquantile([abs(x) for x in vals], ws, 0.5),
    "w_abs_dc_p90": wquantile([abs(x) for x in vals], ws, 0.9),
    "w_dc_pos_share": float(np.average([x > 0 for x in vals], weights=ws)),
    "u_dc_median": med(vals), "u_abs_dc_median": med([abs(x) for x in vals]),
    "u_dc_pos_share": float(np.mean([x > 0 for x in vals])),
    "u_abs_dc_p90": float(np.percentile([abs(x) for x in vals], 90))}
# weighted per rc |D_c| median
out["weighted_absdc_by_rc"] = {}
for rc in sorted(set(t["rc"] for t in band)):
    s2 = [t for t in band if t["rc"] == rc]
    out["weighted_absdc_by_rc"][str(rc)] = {
        "w": wquantile([abs(t["d_c"]) for t in s2], [w[t["G"]] for t in s2], 0.5),
        "u": med([abs(t["d_c"]) for t in s2])}

json.dump(out, open(sys.argv[3], "w"), indent=2, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ("n_trials", "n_merged", "merged_rate", "resid_all_zero")}, ensure_ascii=False))
print("replication all_match:", rep["all_match"])
for k, c in checks.items():
    if not c["match"]:
        print("MISMATCH", k, c)
print("zero_line crossings:", {G: out["zero_line"][G]["crossings_interp"] for G in out["zero_line"]})
print("weighted:", json.dumps(out["weighted"], ensure_ascii=False))
