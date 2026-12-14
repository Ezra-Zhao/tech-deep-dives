"""Posthoc decomposition for 2026-12-13 pooldiff bench. All numbers from bench JSON."""
import json, math, statistics as st
import numpy as np

B = json.load(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-13-pooldiff-decomp-bench.json"))
KEYS = ("m7", "m3", "raw")
def pct(x): return round(100 * x, 2)

out = {}
# truth
t1, t2 = B["pools"]["X1"]["truth"], B["pools"]["X2"]["truth"]
out["D_truth_median_r2_pct"] = pct(math.log(t2["median_r2"] / t1["median_r2"]))
out["D_truth_mean_r2_pct"] = pct(math.log(t2["mean_r2"] / t1["mean_r2"]))
# per-pool all radii stats: median of per-scene median_r2
for pn in ("X1", "X2"):
    meds = [float(np.median(np.array(sd["bloom_radii"], dtype=float) ** 2)) for sd in B["pools"][pn]["scenes"]]
    out[f"{pn}_scene_median_r2"] = meds
out["D_truth_sceneavg_median_r2_pct"] = pct(np.mean([math.log(m) for m in out["X2_scene_median_r2"]]) - np.mean([math.log(m) for m in out["X1_scene_median_r2"]]))

per = {}
for key in KEYS:
    d = {}
    refs = {}
    for pn in ("X1", "X2"):
        scene_refs = [sd["per_scene_ref"][key]["ref"] for sd in B["pools"][pn]["scenes"]]
        refs[pn] = scene_refs
        d[f"{pn}_scene_refs"] = scene_refs
        d[f"{pn}_scene_log_mean_pct_ref"] = None
        d[f"{pn}_G_pool_pct"] = pct(math.log(B["pools"][pn]["pooled_ref"][key]["ref"]) - np.mean([math.log(r) for r in scene_refs]))
        d[f"{pn}_scene_sd_pct"] = pct(float(np.std([math.log(r) for r in scene_refs], ddof=1)))
        d[f"{pn}_scene_range_pct"] = pct(max(math.log(r) for r in scene_refs) - min(math.log(r) for r in scene_refs))
    d["D_pct"] = pct(math.log(B["pools"]["X2"]["pooled_ref"][key]["ref"] / B["pools"]["X1"]["pooled_ref"][key]["ref"]))
    d["D_scene_pct"] = pct(np.mean([math.log(r) for r in refs["X2"]]) - np.mean([math.log(r) for r in refs["X1"]]))
    d["composition_pct"] = round(d["X2_G_pool_pct"] - d["X1_G_pool_pct"], 2)
    d["identity_check_pct"] = round(d["D_scene_pct"] + d["composition_pct"], 2)
    d["residual_after_truth_pct"] = round(d["D_pct"] - out["D_truth_median_r2_pct"], 2)
    per[key] = d
out["per_estimator"] = per

# recombination groups
groups = {}
for key in KEYS:
    g = {}
    for k in range(5):
        vals = [c[f"ref_{key}"] for c in B["recombination"] if c["k_x2"] == k]
        lv = [math.log(v) for v in vals]
        g[str(k)] = {"n": len(vals), "mean_log_pct_vs_k0": None,
                     "min": min(vals), "max": max(vals),
                     "spread_pct": pct(max(lv) - min(lv)),
                     "mean_ref": round(float(np.mean(vals)), 1),
                     "mean_log": float(np.mean(lv))}
    base = g["0"]["mean_log"]
    for k in range(5):
        g[str(k)]["mean_log_pct_vs_k0"] = pct(g[str(k)]["mean_log"] - base)
    g["k4_minus_k0_pct"] = pct(g["4"]["mean_log"] - base)
    mono = all(g[str(k + 1)]["mean_log"] >= g[str(k)]["mean_log"] - 0.005 for k in range(4))
    g["monotone_tol0.5pt"] = mono
    groups[key] = g
out["recombination"] = groups
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-13-pooldiff-decomp-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
