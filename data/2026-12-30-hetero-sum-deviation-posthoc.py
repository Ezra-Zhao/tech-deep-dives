"""Posthoc summary for 2026-12-30 hetero-radius sum-deviation bench.
Recomputes every prereg criterion and group statistic from raw trials."""
import json, statistics as st
from collections import defaultdict

D = json.load(open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-30-hetero-sum-deviation-bench.json"))
T = D["trials"]
out = {}

def med(x): return st.median(x) if x else None
def mean(x): return st.mean(x) if x else None

out["n_trials"] = len(T)
out["resid_all_zero"] = all(abs(t["resid"]) <= 1 for t in T)
out["ie_resid_all_zero"] = all(t["ie_resid"] == 0 for t in T)
out["ov_ab_max"] = max(t["ov_ab"] for t in T)
out["triple_max"] = max(t["triple"] for t in T)

M = [t for t in T if t["merged_both"]]
out["n_merged"] = len(M)
out["merged_by_G"] = {str(g): [sum(1 for t in T if t["G"] == g and t["merged_both"]), sum(1 for t in T if t["G"] == g)] for g in (8, 16, 24)}
out["merged_by_pair"] = {f"{p[0]}-{p[1]}": [sum(1 for t in T if (t["r_small"], t["r_large"]) == p and t["merged_both"]), sum(1 for t in T if (t["r_small"], t["r_large"]) == p)] for p in D["pairs"]}

# contour availability
Mc = [t for t in M if t["d_c"] is not None]
out["n_merged_contour"] = len(Mc)
out["missing_contour_by_rc"] = {str(rc): sum(1 for t in M if t["rc"] == rc and t["d_c"] is None) for rc in D["rcs"]}

# P2 sign partition
g8 = [t["d_c"] for t in Mc if t["G"] == 8]
nom = [t["d_c"] for t in Mc if t["G"] == 24 and t["rc"] <= 12]
out["P2"] = {"G8_dc_median": med(g8), "G24_rc_le12_dc_median": med(nom), "n_nominal": len(nom)}

# pooled three accounts (merged, pixel)
ov = [t["overlap"] for t in M]; ci = [t["close_int"] for t in M]; oi = [t["open_int"] for t in M]; dpx = [t["d_px"] for t in M]
out["pooled_px"] = {"overlap_med": med(ov), "close_med": med(ci), "open_med": med(oi), "d_px_med": med(dpx),
                    "overlap_mean": mean(ov), "close_mean": mean(ci), "open_mean": mean(oi), "d_px_mean": mean(dpx)}
tot = abs(mean(ov)) + abs(mean(ci)) + abs(mean(oi))
out["shares_mean_abs"] = {"overlap": abs(mean(ov)) / tot, "close": abs(mean(ci)) / tot, "open": abs(mean(oi)) / tot}
dc = [t["d_c"] for t in Mc]
out["dc"] = {"median": med(dc), "abs_median": med([abs(x) for x in dc]),
             "neg_share": sum(1 for x in dc if x < 0) / len(dc), "pos_share": sum(1 for x in dc if x > 0) / len(dc),
             "abs_p90": sorted(abs(x) for x in dc)[int(0.9 * len(dc))], "abs_max": max(abs(x) for x in dc),
             "rel_err_median": med([abs(t["d_c"]) / t["a_merged_c"] for t in Mc])}

# by G table
out["by_G"] = {}
for g in (8, 16, 24):
    s = [t for t in M if t["G"] == g]; sc = [t for t in Mc if t["G"] == g]
    out["by_G"][str(g)] = {"n": len(s), "overlap_med": med([t["overlap"] for t in s]),
                           "close_med": med([t["close_int"] for t in s]), "open_med": med([t["open_int"] for t in s]),
                           "d_px_med": med([t["d_px"] for t in s]), "d_c_med": med([t["d_c"] for t in sc])}
# by rc table
out["by_rc"] = {}
for rc in D["rcs"]:
    s = [t for t in M if t["rc"] == rc]; sc = [t for t in Mc if t["rc"] == rc]
    out["by_rc"][str(rc)] = {"n": len(s), "overlap_med": med([t["overlap"] for t in s]),
                             "close_med": med([t["close_int"] for t in s]), "open_med": med([t["open_int"] for t in s]),
                             "d_px_med": med([t["d_px"] for t in s]),
                             "d_c_med": med([t["d_c"] for t in sc]) if sc else None,
                             "abs_dc_med": med([abs(t["d_c"]) for t in sc]) if sc else None}
# by pair
out["by_pair"] = {}
for p in D["pairs"]:
    s = [t for t in M if (t["r_small"], t["r_large"]) == tuple(p)]; sc = [t for t in Mc if (t["r_small"], t["r_large"]) == tuple(p)]
    out["by_pair"][f"{p[0]}-{p[1]}"] = {"n": len(s), "overlap_med": med([t["overlap"] for t in s]),
                                        "d_c_med": med([t["d_c"] for t in sc]), "abs_dc_med": med([abs(t["d_c"]) for t in sc]),
                                        "close_med": med([t["close_int"] for t in s])}

# P3 per-side
pos = [t for t in M if t["overlap"] > 0]
out["P3"] = {"n_overlap_pos": len(pos),
             "share_large_gt_small": sum(1 for t in pos if t["ov_large"] > t["ov_small"]) / len(pos),
             "share_equal": sum(1 for t in pos if t["ov_large"] == t["ov_small"]) / len(pos),
             "share_small_gt": sum(1 for t in pos if t["ov_large"] < t["ov_small"]) / len(pos),
             "diff_median_by_rc": {str(rc): med([t["ov_large"] - t["ov_small"] for t in pos if t["rc"] == rc]) for rc in D["rcs"]},
             "diff_median_by_pair": {f"{p[0]}-{p[1]}": med([t["ov_large"] - t["ov_small"] for t in pos if (t["r_small"], t["r_large"]) == tuple(p)]) for p in D["pairs"]},
             "diff_median_by_G": {str(g): med([t["ov_large"] - t["ov_small"] for t in pos if t["G"] == g]) for g in (8, 16, 24)},
             "ov_small_med": med([t["ov_small"] for t in pos]), "ov_large_med": med([t["ov_large"] for t in pos])}
# per-side vs total overlap check
out["side_sum_vs_overlap"] = {"max_abs_diff": max(abs(t["ov_small"] + t["ov_large"] + t["ov_ab"] - t["triple"] - t["overlap"]) for t in T)}

# P4 close_int
out["P4"] = {"close_pos_share": sum(1 for t in M if t["close_int"] > 0) / len(M),
             "open_pos_share": sum(1 for t in M if t["open_int"] > 0) / len(M),
             "close_med_by_rc": {str(rc): med([t["close_int"] for t in M if t["rc"] == rc]) for rc in D["rcs"]}}

# nominal no-overlap zone fuzz (all trials, like 12-21)
nomz = [t for t in T if t["rc"] <= t["G"] / 2]
out["nominal_zone"] = {"n": len(nomz), "n_overlap_pos": sum(1 for t in nomz if t["overlap"] > 0),
                       "overlap_med": med([t["overlap"] for t in nomz]), "overlap_max": max(t["overlap"] for t in nomz)}

# bridge alone area medians (replication anchor vs 2026-12-14 table)
out["bridge_c_median_by_rc"] = {str(rc): med([t["bridge_c"] for t in T if t["rc"] == rc and t["bridge_c"] is not None]) for rc in D["rcs"]}
# alone bud areas by radius
areas = defaultdict(list)
for t in T:
    areas[t["r_small"]].append(t["alone_a_c"]); areas[t["r_large"]].append(t["alone_b_c"])
out["bud_area_c_median_by_r"] = {str(r): med([a for a in v if a is not None]) for r, v in sorted(areas.items())}

# Spearman D_c vs D_px
try:
    from scipy.stats import spearmanr
    out["spearman_dc_dpx"] = float(spearmanr([t["d_c"] for t in Mc], [t["d_px"] for t in Mc]).statistic)
    paired = [t["d_c"] - t["d_px"] for t in Mc]
    out["dc_minus_dpx_median"] = med(paired)
    out["spearman_absdc_rc"] = float(spearmanr([abs(t["d_c"]) for t in Mc], [t["rc"] for t in Mc]).statistic)
except ImportError:
    out["spearman_dc_dpx"] = None

# zero crossing by rc (dc medians) and by pair x G sign counts
out["dc_sign_by_pair_G"] = {}
for p in D["pairs"]:
    for g in (8, 16, 24):
        sc = [t["d_c"] for t in Mc if (t["r_small"], t["r_large"]) == tuple(p) and t["G"] == g]
        if sc: out["dc_sign_by_pair_G"][f"{p[0]}-{p[1]}/G{g}"] = med(sc)

with open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-30-hetero-sum-deviation-posthoc.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
