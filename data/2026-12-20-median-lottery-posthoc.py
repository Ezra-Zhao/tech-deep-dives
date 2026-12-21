"""Posthoc for 2026-12-20 median lottery bench: all prereg metrics from bench.json raw values."""
import json, math, itertools
import numpy as np

BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
B = json.load(open(f"{BASE}/2026-12-20-median-lottery-bench.json"))
KEYS = ("m7", "m3", "raw")
pools = sorted(B["pools"].keys())

def sd(x): return float(np.std(np.array(x, dtype=float), ddof=1))

out = {}
# pool-level
pool_log = {}
for pn in pools:
    P = B["pools"][pn]
    pool_log[pn] = {"log_median_r2": math.log(P["truth"]["median_r2"]),
                    "log_mean_r2": math.log(P["truth"]["mean_r2"]),
                    **{f"log_ref_{k}": math.log(P["pooled_ref"][k]["ref"]) for k in KEYS}}
out["pool_values"] = {pn: {"median_r2": B["pools"][pn]["truth"]["median_r2"],
                          "mean_r2": B["pools"][pn]["truth"]["mean_r2"],
                          **{k: B["pools"][pn]["pooled_ref"][k]["ref"] for k in KEYS}} for pn in pools}
out["pool_sd_pct"] = {"median_r2": round(sd([pool_log[p]["log_median_r2"] for p in pools]) * 100, 2),
                     "mean_r2": round(sd([pool_log[p]["log_mean_r2"] for p in pools]) * 100, 2),
                     **{k: round(sd([pool_log[p][f"log_ref_{k}"] for p in pools]) * 100, 2) for k in KEYS}}
out["median_mean_sd_ratio"] = round(out["pool_sd_pct"]["median_r2"] / out["pool_sd_pct"]["mean_r2"], 3)

# pairwise
pairs = []
for a, b in itertools.combinations(pools, 2):
    rec = {"pair": f"{a}-{b}", "D_truth_pct": round((pool_log[b]["log_median_r2"] - pool_log[a]["log_median_r2"]) * 100, 2)}
    for k in KEYS:
        rec[f"D_{k}_pct"] = round((pool_log[b][f"log_ref_{k}"] - pool_log[a][f"log_ref_{k}"]) * 100, 2)
    pairs.append(rec)
out["pairs"] = pairs
def summ(vals):
    v = np.array([abs(x) for x in vals], dtype=float)
    return {"median_abs": round(float(np.median(v)), 2), "mean_abs": round(float(np.mean(v)), 2),
            "max_abs": round(float(np.max(v)), 2), "min_abs": round(float(np.min(v)), 2)}
out["pair_summary"] = {"D_truth": summ([p["D_truth_pct"] for p in pairs]),
                       **{k: summ([p[f"D_{k}_pct"] for k in [k] for p in pairs]) if False else summ([p[f"D_{k}_pct"] for p in pairs]) for k in KEYS}}
same = sum(1 for p in pairs if (p["D_truth_pct"] > 0) == (p["D_m7_pct"] > 0))
out["sign_agree_m7"] = {"same": same, "n": len(pairs), "rate": round(same / len(pairs), 3)}
# correlations
for k in KEYS:
    x = [pool_log[p]["log_median_r2"] for p in pools]; y = [pool_log[p][f"log_ref_{k}"] for p in pools]
    out[f"pearson_pool_{k}"] = round(float(np.corrcoef(x, y)[0, 1]), 3)
    xp = [p["D_truth_pct"] for p in pairs]; yp = [p[f"D_{k}_pct"] for p in pairs]
    out[f"pearson_pair_{k}"] = round(float(np.corrcoef(xp, yp)[0, 1]), 3)

# scaling
sc = {}
for kk, groups in B["scaling"].items():
    rec = {"n_groups": len(groups), "mean_n_blooms": round(float(np.mean([g["n_blooms"] for g in groups])), 2)}
    rec["sd_median_r2_pct"] = round(sd([math.log(g["median_r2"]) for g in groups]) * 100, 2)
    rec["sd_mean_r2_pct"] = round(sd([math.log(g["mean_r2"]) for g in groups]) * 100, 2)
    for k in KEYS:
        rec[f"sd_ref_{k}_pct"] = round(sd([math.log(g[f"ref_{k}"]) for g in groups]) * 100, 2)
    sc[kk] = rec
out["scaling"] = sc
for k in KEYS + ("median_r2",):
    field = f"sd_ref_{k}_pct" if k in KEYS else "sd_median_r2_pct"
    xs = [math.log(sc[kk]["mean_n_blooms"]) for kk in ("1", "2", "4", "8")]
    ys = [math.log(sc[kk][field] / 100) for kk in ("1", "2", "4", "8")]
    slope = float(np.polyfit(xs, ys, 1)[0])
    out[f"slope_{k}"] = round(slope, 3)
    out[f"ratio8over1_{k}"] = round(sc["8"][field] / sc["1"][field], 3)
json.dump(out, open(f"{BASE}/2026-12-20-median-lottery-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
