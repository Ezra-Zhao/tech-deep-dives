"""Posthoc analysis for 2026-12-21 merged-area sum bench. Recomputes every
article number from the bench raw JSON."""
import json, statistics as st
from collections import defaultdict

D = "/home/hatch/workspace/your_files/顶刊技术文章/data"
B = json.load(open(f"{D}/2026-12-21-merged-area-sum-bench.json"))
T = B["trials"]
M = [t for t in T if t["merged_both"]]
MC = [t for t in M if t["d_c"] is not None]

def med(xs): return round(st.median(xs), 1) if xs else None
def spearman(xs, ys):
    def ranks(v):
        s = sorted(range(len(v)), key=lambda i: v[i]); r = [0]*len(v)
        for k, i in enumerate(s): r[i] = k
        return r
    rx, ry = ranks(xs), ranks(ys)
    n = len(xs); mx, my = sum(rx)/n, sum(ry)/n
    cov = sum((a-mx)*(b-my) for a, b in zip(rx, ry))
    vx = sum((a-mx)**2 for a in rx); vy = sum((b-my)**2 for b in ry)
    return round(cov / (vx*vy) ** 0.5, 3)

out = {}
out["n_trials"] = len(T)
out["n_merged"] = len(M)
out["merge_rate_by_G"] = {str(g): round(sum(1 for t in T if t["G"] == g and t["merged_both"]) / sum(1 for t in T if t["G"] == g), 4) for g in (8, 16, 24)}
out["resid_max_abs"] = max(abs(t["resid"]) for t in T)
out["resid_all_zero"] = all(t["resid"] == 0 for t in T)
out["overlap_and_mismatch"] = sum(1 for t in T if t["overlap"] != t["overlap_and"])

# P1 sign zones (contour)
ov_zone = [t["d_c"] for t in MC if t["G"] == 8]
no_zone = [t["d_c"] for t in MC if t["G"] == 24 and t["rc"] <= 12]
out["P1"] = {"overlap_zone_G8_median_dc": med(ov_zone), "n": len(ov_zone),
             "nooverlap_zone_G24_rc_le12_median_dc": med(no_zone), "n2": len(no_zone)}
# all-zone medians by G
out["dc_median_by_G"] = {str(g): med([t["d_c"] for t in MC if t["G"] == g]) for g in (8, 16, 24)}
out["dpx_median_by_G"] = {str(g): med([t["d_px"] for t in M if t["G"] == g]) for g in (8, 16, 24)}

# P2 overlap morphology
out["P2_overlap_zero_when_rc_le_Ghalf"] = all(t["overlap"] == 0 for t in T if t["rc"] <= t["G"] / 2)
out["overlap_median_by_rc"] = {str(rc): med([t["overlap"] for t in M if t["rc"] == rc]) for rc in (6, 8, 10, 12, 14, 16, 18)}
out["overlap_median_by_G"] = {str(g): med([t["overlap"] for t in M if t["G"] == g]) for g in (8, 16, 24)}
out["overlap_median_by_rc_G"] = {f"rc{rc}": {str(g): med([t["overlap"] for t in M if t["rc"] == rc and t["G"] == g]) for g in (8, 16, 24)} for rc in (6, 8, 10, 12, 14, 16, 18)}

# P3 close_int
out["P3_close_int_pos_share"] = round(sum(1 for t in M if t["close_int"] > 0) / len(M), 4)
out["close_int_median_by_rc"] = {str(rc): med([t["close_int"] for t in M if t["rc"] == rc]) for rc in (6, 8, 10, 12, 14, 16, 18)}
out["open_int_median_by_rc"] = {str(rc): med([t["open_int"] for t in M if t["rc"] == rc]) for rc in (6, 8, 10, 12, 14, 16, 18)}
out["open_int_pos_share"] = round(sum(1 for t in M if t["open_int"] > 0) / len(M), 4)

# component medians pooled (merged)
out["components_pooled_median"] = {
    "neg_overlap": med([-t["overlap"] for t in M]),
    "close_int": med([t["close_int"] for t in M]),
    "open_int": med([t["open_int"] for t in M]),
    "d_px": med([t["d_px"] for t in M]),
    "d_c": med([t["d_c"] for t in MC])}
out["components_pooled_mean"] = {
    "neg_overlap": round(st.mean([-t["overlap"] for t in M]), 1),
    "close_int": round(st.mean([t["close_int"] for t in M]), 1),
    "open_int": round(st.mean([t["open_int"] for t in M]), 1),
    "d_px": round(st.mean([t["d_px"] for t in M]), 1)}

# P5 prescription error
absdc = [abs(t["d_c"]) for t in MC]
out["P5"] = {"abs_dc_median": med(absdc),
             "spearman_rc_absdc": spearman([t["rc"] for t in MC], absdc),
             "rel_err_median_pct": round(st.median([abs(t["d_c"]) / t["a_merged_c"] for t in MC]) * 100, 2),
             "abs_dc_p90": round(sorted(absdc)[int(0.9 * len(absdc))], 1),
             "abs_dc_max": max(absdc)}
out["dc_by_rc_median"] = {str(rc): med([t["d_c"] for t in MC if t["rc"] == rc]) for rc in (6, 8, 10, 12, 14, 16, 18)}
out["absdc_by_rc_median"] = {str(rc): med([abs(t["d_c"]) for t in MC if t["rc"] == rc]) for rc in (6, 8, 10, 12, 14, 16, 18)}
out["dc_by_r_median"] = {str(r): med([t["d_c"] for t in MC if t["r"] == r]) for r in (11, 12, 13, 14)}

# P6 radius effect on overlap, G=8 rc>=12
out["P6_overlap_median_by_r_G8_rcge12"] = {str(r): med([t["overlap"] for t in M if t["G"] == 8 and t["rc"] >= 12 and t["r"] == r]) for r in (11, 12, 13, 14)}

# missing contour cases
out["n_merged_missing_dc"] = len(M) - len(MC)
out["missing_dc_by_rc"] = {str(rc): sum(1 for t in M if t["rc"] == rc and t["d_c"] is None) for rc in (6, 8, 10, 12, 14, 16, 18)}

# correlation d_px vs d_c
both = [(t["d_px"], t["d_c"]) for t in MC]
out["spearman_dpx_dc"] = spearman([a for a, _ in both], [b for _, b in both])
out["dc_minus_dpx_median"] = med([t["d_c"] - t["d_px"] for t in MC])

# share accounting: mean absolute components
ma = {"overlap": st.mean([t["overlap"] for t in M]),
      "close_int_abs": st.mean([abs(t["close_int"]) for t in M]),
      "open_int_abs": st.mean([abs(t["open_int"]) for t in M])}
tot = ma["overlap"] + ma["close_int_abs"] + ma["open_int_abs"]
out["mean_abs_shares_pct"] = {k: round(v / tot * 100, 1) for k, v in ma.items()}

# per (G) component medians table for article
out["by_G_components"] = {}
for g in (8, 16, 24):
    sub = [t for t in M if t["G"] == g]
    out["by_G_components"][str(g)] = {
        "n": len(sub), "neg_overlap_med": med([-t["overlap"] for t in sub]),
        "close_int_med": med([t["close_int"] for t in sub]),
        "open_int_med": med([t["open_int"] for t in sub]),
        "d_px_med": med([t["d_px"] for t in sub]),
        "d_c_med": med([t["d_c"] for t in sub if t["d_c"] is not None])}

# sign of D_c overall
out["dc_neg_share"] = round(sum(1 for t in MC if t["d_c"] < 0) / len(MC), 4)
out["dc_pos_share"] = round(sum(1 for t in MC if t["d_c"] > 0) / len(MC), 4)

json.dump(out, open(f"{D}/2026-12-21-merged-area-sum-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
