import json
B = json.load(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-11-28-fragmentation-guard-bench.json"))
out = {}
# per-scene points
pts = []
for pool, pd in B["pools"].items():
    for sc in pd["scenes"]:
        base_t = sc["per_scale"]["1.0"]["r_truth"]; base_p = sc["per_scale"]["1.0"]["r_proxy"]
        for s_str, r in sc["per_scale"].items():
            s = float(s_str)
            pts.append({"pool": pool, "seed": sc["seed"], "s": s, "err_raw": r["err_raw"],
                        "bad": abs(r["err_raw"]) > 0.10 if r["err_raw"] is not None else None,
                        "r_truth": r["r_truth"], "r_proxy": r["r_proxy"],
                        "r_rel_truth": round(r["r_truth"]/base_t - 1, 4),
                        "r_rel_proxy": round(r["r_proxy"]/base_p - 1, 4) if base_p else None,
                        "n_raw_cc": r["n_raw_cc"]})
out["n_points"] = len(pts)
# P1: s=0.8 per-scene
p08 = [p for p in pts if p["s"] == 0.8]
out["s08_scenes"] = p08
out["P1"] = {"n_bad": sum(p["bad"] for p in p08), "n_le5": sum(abs(p["err_raw"]) <= 0.05 for p in p08)}
# P2 pooled
out["pooled"] = {pool: pd["pooled"] for pool, pd in B["pools"].items()}
# P3/P4 discrimination over all per-scene points
for key, rel in (("truth", "r_rel_truth"), ("proxy", "r_rel_proxy")):
    tp = sum(1 for p in pts if p["bad"] and p[rel] >= 0.30)
    fn = sum(1 for p in pts if p["bad"] and p[rel] < 0.30)
    fp = sum(1 for p in pts if not p["bad"] and p[rel] >= 0.30)
    tn = sum(1 for p in pts if not p["bad"] and p[rel] < 0.30)
    out[f"disc_{key}"] = {"tp": tp, "fn": fn, "fp": fp, "tn": tn,
                          "sens": round(tp/(tp+fn), 4) if tp+fn else None,
                          "fpr": round(fp/(fp+tn), 4) if fp+tn else None}
# absolute R>=1.30 line too
for key in ("r_truth", "r_proxy"):
    tp = sum(1 for p in pts if p["bad"] and p[key] >= 1.30)
    fn = sum(1 for p in pts if p["bad"] and p[key] < 1.30)
    fp = sum(1 for p in pts if not p["bad"] and p[key] >= 1.30)
    tn = sum(1 for p in pts if not p["bad"] and p[key] < 1.30)
    out[f"disc_abs_{key}"] = {"tp": tp, "fn": fn, "fp": fp, "tn": tn,
                              "sens": round(tp/(tp+fn), 4) if tp+fn else None,
                              "fpr": round(fp/(fp+tn), 4) if fp+tn else None}
# P5/P6 pooled series
for pool, pd in B["pools"].items():
    out[f"pooled_err_{pool}"] = {str(r["s"]): r["err_raw"] for r in pd["pooled"]}
    out[f"pooled_rtruth_{pool}"] = {str(r["s"]): r["r_truth"] for r in pd["pooled"]}
# BAD inventory
out["bad_points"] = [p for p in pts if p["bad"]]
out["all_points"] = pts
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-11-28-fragmentation-guard-posthoc.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("all_points", "pooled", "s08_scenes", "bad_points")}, indent=1))
print("BAD points:", len(out["bad_points"]))
for p in out["bad_points"]:
    print(p)
print("s=0.8 scenes:")
for p in p08:
    print(p)
