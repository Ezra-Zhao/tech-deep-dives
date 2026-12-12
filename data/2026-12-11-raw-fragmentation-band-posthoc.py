"""Posthoc summary for 2026-12-11 RAW fragmentation band bench."""
import json, math
import numpy as np

def spearmanr(x, y):
    def ranks(v):
        v = np.asarray(v, dtype=float)
        order = np.argsort(v); r = np.empty(len(v), dtype=float)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            r[order[i:j + 1]] = (i + j) / 2.0 + 1
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    rho = float(np.corrcoef(rx, ry)[0, 1])
    return rho, float("nan")

BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
D = json.load(open(f"{BASE}/2026-12-11-raw-fragmentation-band-bench.json"))
SCALES = D["scales"]

def band(points):
    """points: list of (s, err) descending s. Return entry/exit/width/depth per prereg -5% line."""
    entry = exit_ = None
    for s, e in points:
        if entry is None and e is not None and e < -0.05:
            entry = s
        elif entry is not None and e is not None and e >= -0.05:
            exit_ = s
            break
    width = round(entry - exit_, 4) if (entry is not None and exit_ is not None) else None
    inband = [e for s, e in points if e is not None and e < -0.05]
    return {"entry": entry, "exit": exit_, "width": width,
            "n_inband": len(inband), "depth_min_err": min(inband) if inband else None}

out = {}
pooled_pts = [(p["s"], p["err"]) for p in D["pooled"]]
out["pooled_curve"] = [{"s": s, "err": e} for s, e in pooled_pts]
out["pooled_band_m5"] = band(pooled_pts)
# sensitivity with -10% line (posthoc, labelled)
def band10(points):
    entry = exit_ = None
    for s, e in points:
        if entry is None and e is not None and e < -0.10:
            entry = s
        elif entry is not None and e is not None and e >= -0.10:
            exit_ = s; break
    return {"entry": entry, "exit": exit_,
            "width": round(entry - exit_, 4) if (entry and exit_) else None}
out["pooled_band_m10_posthoc"] = band10(pooled_pts)
out["pooled_frag"] = [{"s": p["s"], "frag_ratio": p["frag_ratio"], "n_raw": p["n_raw"]} for p in D["pooled"]]

per_scene = []
for sc in D["scenes"]:
    pts = [(float(s), sc["per_scale"][s]["err"]) for s in [str(x) for x in SCALES]]
    b = band(pts)
    e80 = sc["per_scale"]["0.8"]["err"]
    per_scene.append({"pool": sc["pool"], "seed": sc["seed"],
                      "actual": [sc["actual_blooms"], sc["actual_buds"]],
                      "radius_mean": sc["bloom_radius_mean"], "radius_std": sc["bloom_radius_std"],
                      "share_r_ge42": sc["share_r_ge42"],
                      "err_0.8": e80, "err_1.0": sc["per_scale"]["1.0"]["err"],
                      "err_0.65": sc["per_scale"]["0.65"]["err"],
                      "band": b,
                      "frag_1.0": sc["per_scale"]["1.0"]["frag_ratio"],
                      "frag_0.8": sc["per_scale"]["0.8"]["frag_ratio"],
                      "frag_0.65": sc["per_scale"]["0.65"]["frag_ratio"]})
out["per_scene"] = per_scene
e80s = [p["err_0.8"] for p in per_scene]
out["err08_range"] = [min(e80s), max(e80s)]
out["err08_spread_pp"] = round((max(e80s) - min(e80s)) * 100, 2)
for cov in ("radius_mean", "radius_std", "share_r_ge42"):
    xs = [p[cov] for p in per_scene]
    rho, pv = spearmanr(xs, e80s)
    out[f"spearman_err08_vs_{cov}"] = {"rho": round(float(rho), 4), "p": round(float(pv), 4)}
# per-pool curves
for pool in ("A", "B"):
    pass
out["pooled_err"] = {str(p["s"]): p["err"] for p in D["pooled"]}
json.dump(out, open(f"{BASE}/2026-12-11-raw-fragmentation-band-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
