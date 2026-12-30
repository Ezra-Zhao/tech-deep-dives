"""Post-hoc summary for 2026-12-29 convex-deficit bench. Recomputes every
number from the raw bench json, checks prereg P1-P7, and verifies the
replication anchor against the 2026-12-21 bench raw data."""
import json, statistics as st
from collections import defaultdict

NEW = json.load(open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-29-convex-deficit-bench.json"))
OLD = json.load(open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-21-merged-area-sum-bench.json"))
trials = NEW["trials"]
merged = [t for t in trials if t["merged_both"]]

def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 2) if xs else None

def spearman(xs, ys):
    pairs = sorted(zip(xs, ys))
    rx = {id(p): i for i, p in enumerate(pairs)}
    # rank with ties averaged
    def ranks(vals):
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        r = [0.0] * len(vals)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    a, b = ranks(xs), ranks(ys)
    n = len(xs)
    ma, mb = sum(a) / n, sum(b) / n
    num = sum((a[i] - ma) * (b[i] - mb) for i in range(n))
    den = (sum((v - ma) ** 2 for v in a) * sum((v - mb) ** 2 for v in b)) ** 0.5
    return round(num / den, 4) if den else None

out = {}
out["n_trials"] = len(trials)
out["n_merged"] = len(merged)

# P7 replication vs 2026-12-21
old_idx = {(t["r"], t["G"], t["rc"], t["rep"]): t for t in OLD["trials"]}
mismatch = 0
for t in trials:
    o = old_idx[(t["r"], t["G"], t["rc"], t["rep"])]
    if (t["close_int"], t["open_int"], t["overlap"], t["merged_both"]) != \
       (o["close_int"], o["open_int"], o["overlap"], o["merged_both"]):
        mismatch += 1
out["p7_replication_mismatches"] = mismatch

# P1 deficit_raw median by rc (merged)
by_rc = {}
for rc in NEW["rcs"]:
    sub = [t for t in merged if t["rc"] == rc]
    by_rc[rc] = {"n": len(sub), "deficit_raw_med": med([t["deficit_raw"] for t in sub]),
                 "close_int_med": med([t["close_int"] for t in sub]),
                 "deficit_drop_med": med([t["deficit_drop"] for t in sub]),
                 "deficit_ratio_med": med([t["deficit_ratio"] for t in sub])}
out["by_rc"] = by_rc
seq = [by_rc[rc]["deficit_raw_med"] for rc in NEW["rcs"]]
out["p1_deficit_by_rc"] = seq
out["p1_rises"] = sum(1 for a, b in zip(seq, seq[1:]) if b > a)

# P2 ratio at rc=6 and rc=18
out["p2_ratio_rc6"] = by_rc[6]["deficit_ratio_med"]
out["p2_ratio_rc18"] = by_rc[18]["deficit_ratio_med"]

# P3 close_int vs deficit_drop
xs = [t["close_int"] for t in merged]; ys = [t["deficit_drop"] for t in merged]
out["p3_spearman_closeint_deficitdrop"] = spearman(xs, ys)
ratios = [t["deficit_drop"] / t["cd_comb"] for t in merged if t["cd_comb"] > 0]
out["p3_drop_over_cdcomb_median"] = round(st.median(ratios), 3) if ratios else None
out["p3_drop_over_cdcomb_p10_p90"] = [round(sorted(ratios)[int(0.1 * len(ratios))], 3),
                                      round(sorted(ratios)[int(0.9 * len(ratios)) - 1], 3)] if ratios else None
# also close_int vs deficit_raw itself
out["spearman_closeint_deficitraw"] = spearman(xs, [t["deficit_raw"] for t in merged])

# P4 added pixels inside hull (pooled pixel share)
tot_add = sum(t["n_added_close"] for t in merged)
tot_in = sum(round(t["added_in_hull_frac"] * t["n_added_close"]) if t["added_in_hull_frac"] is not None else 0 for t in merged)
out["p4_added_in_hull_pooled_frac"] = round(tot_in / tot_add, 4) if tot_add else None
out["p4_n_added_total"] = tot_add

# P5 neck geometry (ncomp_raw==1, merged)
neck = [t for t in merged if t["ncomp_raw"] == 1 and t["sum_depth"] is not None]
out["p5_n_single_component_merged"] = len(neck)
out["p5_ncomp1_share_of_merged"] = round(len(neck) / len(merged), 3)
sd_by_rc = {}
for rc in NEW["rcs"]:
    sub = [t for t in neck if t["rc"] == rc]
    sd_by_rc[rc] = {"n": len(sub), "sum_depth_med": med([t["sum_depth"] for t in sub]),
                    "max_depth_med": med([t["max_depth"] for t in sub]),
                    "n_def_med": med([t["n_def"] for t in sub])}
out["p5_by_rc"] = sd_by_rc
seq5 = [sd_by_rc[rc]["sum_depth_med"] for rc in NEW["rcs"] if sd_by_rc[rc]["sum_depth_med"] is not None]
out["p5_sumdepth_seq"] = seq5
out["p5_rises"] = sum(1 for a, b in zip(seq5, seq5[1:]) if b > a)
out["p5_ndef_pooled_median"] = med([t["n_def"] for t in neck])

# P6 deficit_raw by G
by_g = {}
for G in NEW["gaps"]:
    sub = [t for t in merged if t["G"] == G]
    by_g[G] = {"n": len(sub), "deficit_raw_med": med([t["deficit_raw"] for t in sub]),
               "close_int_med": med([t["close_int"] for t in sub])}
out["by_g"] = by_g
out["p6_deficit_by_g"] = [by_g[G]["deficit_raw_med"] for G in NEW["gaps"]]

# extras for the article
out["deficit_close_med_by_rc"] = {rc: med([t["deficit_close"] for t in merged if t["rc"] == rc]) for rc in NEW["rcs"]}
out["alone_def_sum_med_by_rc"] = {rc: med([t["alone_def_sum"] for t in merged if t["rc"] == rc]) for rc in NEW["rcs"]}
out["removed_in_deficit_frac_median"] = med([t["removed_in_deficit_frac"] for t in merged])
out["open_int_med"] = med([t["open_int"] for t in merged])
out["deficit_raw_pooled_median"] = med([t["deficit_raw"] for t in merged])
out["deficit_drop_pooled_median"] = med([t["deficit_drop"] for t in merged])
out["close_int_pooled_median"] = med([t["close_int"] for t in merged])
out["cd_comb_pooled_median"] = med([t["cd_comb"] for t in merged])
out["cd_alone_pooled_median"] = med([t["cd_alone"] for t in merged])
# deficit_drop vs close_int per-trial diff distribution
diffs = [t["deficit_drop"] - t["close_int"] for t in merged]
out["drop_minus_closeint_median"] = med(diffs)
# worst/best cells: (G=24, rc=6) vs (G=8, rc=18)
def cell(G, rc):
    sub = [t for t in merged if t["G"] == G and t["rc"] == rc]
    return {"n": len(sub), "deficit_raw_med": med([t["deficit_raw"] for t in sub]),
            "close_int_med": med([t["close_int"] for t in sub]),
            "deficit_drop_med": med([t["deficit_drop"] for t in sub])}
out["cell_G24_rc6"] = cell(24, 6)
out["cell_G8_rc18"] = cell(8, 18)
out["cell_G24_rc18"] = cell(24, 18)
out["cell_G8_rc6"] = cell(8, 6)

with open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-29-convex-deficit-posthoc.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
