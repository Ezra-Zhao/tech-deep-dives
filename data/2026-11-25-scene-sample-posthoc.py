"""Posthoc summary for 2026-11-25 scene-sample bench. All rules frozen in prereg."""
import json, math
import numpy as np

def spearman(x, y):
    def rank(v):
        v = np.asarray(v, dtype=float)
        order = np.argsort(v); r = np.empty(len(v)); i = 0
        sv = v[order]
        while i < len(v):
            j = i
            while j + 1 < len(v) and sv[j + 1] == sv[i]: j += 1
            r[order[i:j + 1]] = (i + j) / 2.0 + 1
            i = j + 1
        return r
    rx, ry = rank(x), rank(y)
    rho = float(np.corrcoef(rx, ry)[0, 1])
    n = len(x)
    t = rho * math.sqrt((n - 2) / max(1e-12, 1 - rho * rho))
    # two-sided p via normal approx (n large); report t alongside
    from math import erf, sqrt
    p = 2 * (1 - 0.5 * (1 + erf(abs(t) / sqrt(2))))
    return rho, p

BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
d = json.load(open(f"{BASE}/2026-11-25-scene-sample-bench.json"))
pts = []
for lv, rec in d["levels"].items():
    pts.extend(rec["scene_points"])
est = [p for p in pts if not p["noest"]]

def band(p, name):
    if name == "s1": return p["s"] == 1.0
    if name == "main": return p["s"] >= 0.35
    if name == "fail": return 0.22 <= p["s"] <= 0.30
    if name == "low": return p["s"] < 0.22

def binof(n):
    if n is None: return None
    if n <= 9: return "B1"
    if n <= 14: return "B2"
    if n <= 21: return "B3"
    if n <= 31: return "B4"
    return "B5"

def summ(ps):
    if not ps: return {"n": 0}
    e = np.array([p["err7"] for p in ps]); ae = np.abs(e)
    return {"n": len(ps), "err_median": round(float(np.median(e)), 4),
            "err_mean": round(float(np.mean(e)), 4),
            "err_iqr": round(float(np.percentile(e, 75) - np.percentile(e, 25)), 4),
            "abserr_p90": round(float(np.percentile(ae, 90)), 4),
            "abserr_max": round(float(ae.max()), 4),
            "bad_rate": round(float(np.mean([p["bad"] for p in ps])), 4),
            "n_bad": int(sum(p["bad"] for p in ps))}

out = {"n_points": len(pts), "n_est": len(est), "n_noest": len(pts) - len(est),
       "elapsed_sec": d["elapsed_sec"], "bins": {}, "threshold": {}, "predictions": {}}

for bname in ["s1", "main", "fail", "low"]:
    out["bins"][bname] = {}
    for b in ["B1", "B2", "B3", "B4", "B5"]:
        out["bins"][bname][b] = summ([p for p in est if band(p, bname) and binof(p["n_up7"]) == b])
    out["bins"][bname]["ALL"] = summ([p for p in est if band(p, bname)])

for bname, min_keep in [("main", 30), ("s1", 10)]:
    rows = []
    for T in [8, 10, 12, 15, 18, 22, 26, 30]:
        keep = [p for p in est if band(p, bname) and p["n_up7"] >= T]
        s = summ(keep)
        ok = bool(s.get("n", 0) >= min_keep and s.get("bad_rate", 1) <= 0.05 and s.get("abserr_p90", 1) <= 0.10)
        rows.append({"T": T, **s, "qualifies": ok})
    tstar = next((r["T"] for r in rows if r["qualifies"]), None)
    out["threshold"][bname] = {"rows": rows, "T_star": tstar}

Tstar = out["threshold"]["main"]["T_star"]
Tuse = Tstar if Tstar is not None else 22
fail_big = [p for p in est if band(p, "fail") and p["n_up7"] >= Tuse]
out["threshold"]["fail_band_at_Tstar"] = {"T_used": Tuse, **summ(fail_big)}
main_big = [p for p in est if band(p, "main") and p["n_up7"] >= Tuse]
out["threshold"]["main_band_at_Tstar"] = {"T_used": Tuse, **summ(main_big)}

# Spearman n_up7 vs |err7|
for bname in ["s1", "main"]:
    ps = [p for p in est if band(p, bname)]
    rho, pv = spearman([p["n_up7"] for p in ps], [abs(p["err7"]) for p in ps])
    out.setdefault("spearman", {})[bname] = {"rho": round(float(rho), 4), "p": float(pv), "n": len(ps)}

# Predictions
s1 = {b: out["bins"]["s1"][b] for b in ["B1", "B2", "B3", "B4", "B5"]}
iqr_ratio = round(s1["B1"]["err_iqr"] / s1["B5"]["err_iqr"], 3) if s1["B5"]["err_iqr"] else None
s1_bad = [p for p in est if p["s"] == 1.0 and p["bad"]]
s1_bad_green = [p for p in s1_bad if p["tier"] == "GREEN"]
ratio_s1 = [p["n_up7"] / p["actual_blooms"] for p in est if p["s"] == 1.0]
ratio_fail = [p["n_up7"] / p["actual_blooms"] for p in est if band(p, "fail")]
out["predictions"] = {
    "P1": {"iqr_B1": s1["B1"]["err_iqr"], "iqr_B5": s1["B5"]["err_iqr"], "iqr_ratio": iqr_ratio,
           "max_abserr_B1_B2_s1": max(s1["B1"]["abserr_max"], s1["B2"]["abserr_max"])},
    "P2": {"n_bad_s1": len(s1_bad), "n_bad_green_s1": len(s1_bad_green),
           "bad_points": [{"seed": p["seed"], "level": p["level"], "err7": p["err7"], "div": p["div"],
                           "tier": p["tier"], "n_up7": p["n_up7"]} for p in s1_bad]},
    "P3": {"T_star_main": Tstar},
    "P4": {"fail_bad_rate_at_T": out["threshold"]["fail_band_at_Tstar"]["bad_rate"],
           "T_used": Tuse, "n": out["threshold"]["fail_band_at_Tstar"]["n"]},
    "P5": {"B5_median_err_s1": s1["B5"]["err_median"], "B5_mean_err_s1": s1["B5"]["err_mean"]},
    "P6": {"ratio_median_s1": round(float(np.median(ratio_s1)), 4),
           "ratio_median_fail": round(float(np.median(ratio_fail)), 4),
           "ratio_iqr_s1": round(float(np.percentile(ratio_s1, 75) - np.percentile(ratio_s1, 25)), 4)},
}
# per-level s=1 detail
out["level_s1"] = {}
for lv in ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]:
    ps = [p for p in est if p["level"] == lv and p["s"] == 1.0]
    out["level_s1"][lv] = {**summ(ps),
                           "errs": [p["err7"] for p in ps],
                           "n_up7s": [p["n_up7"] for p in ps]}
# div invisibility overall main band: bad but GREEN
mb = [p for p in est if band(p, "main") and p["bad"]]
out["main_bad_green"] = {"n_bad_main": len(mb), "n_green": sum(1 for p in mb if p["tier"] == "GREEN")}

# Extra decomposition (descriptive, no new rules): per-scale, per-scene bias, NOEST by band
from collections import defaultdict
per_s = {}
for s in sorted({p["s"] for p in est}, reverse=True):
    ps = [p for p in est if p["s"] == s]
    per_s[str(s)] = {**summ(ps), "err3_median": round(float(np.median([p["err3"] for p in ps])), 4),
                    "err3_bad_rate": round(float(np.mean([abs(p["err3"]) > 0.10 for p in ps])), 4)}
out["per_scale"] = per_s
byscene = defaultdict(list)
for p in est:
    if p["s"] >= 0.35: byscene[p["seed"]].append(p["err7"])
means = {k: float(np.mean(v)) for k, v in byscene.items()}
mvals = np.array(list(means.values()))
allmain = np.array([p["err7"] for p in est if p["s"] >= 0.35])
out["scene_bias"] = {
    "n_scenes": len(means), "scene_mean_median": round(float(np.median(mvals)), 4),
    "scene_mean_min": round(float(mvals.min()), 4), "scene_mean_max": round(float(mvals.max()), 4),
    "n_scene_mean_gt_5pct": int((mvals > 0.05).sum()), "n_scene_mean_negative": int((mvals < 0).sum()),
    "worst_scenes": sorted(((k, round(v, 4)) for k, v in means.items()), key=lambda kv: -kv[1])[:6],
    "lowest_scenes": sorted(((k, round(v, 4)) for k, v in means.items()), key=lambda kv: kv[1])[:3],
    "main_total_std": round(float(allmain.std()), 4),
    "median_within_scene_std_across_s": round(float(np.median([np.std(v) for v in byscene.values()])), 4)}
out["noest_by_band"] = {}
for nm, f in [("main", lambda s: s >= 0.35), ("fail", lambda s: 0.22 <= s <= 0.30), ("low", lambda s: s < 0.22)]:
    tot = [p for p in pts if f(p["s"])]
    out["noest_by_band"][nm] = {"n_noest": int(sum(p["noest"] for p in tot)), "n_total": len(tot)}
me1 = [p["med_err7"] for p in est if p["s"] == 1.0]
out["med_err_s1"] = {"median": round(float(np.median(me1)), 4), "max": round(float(np.max(me1)), 4)}
r1 = [p["n_up7"] / p["actual_blooms"] for p in est if p["s"] == 1.0]
out["predictions"]["P6"]["ratio_eq_1_count_s1"] = int(sum(1 for x in r1 if x == 1.0))
out["predictions"]["P6"]["n_s1"] = len(r1)
rf = [p["n_up7"] / p["actual_blooms"] for p in est if band(p, "fail")]
out["predictions"]["P6"]["ratio_fail_quartiles"] = [round(float(x), 4) for x in np.percentile(rf, [25, 50, 75])]
json.dump(out, open(f"{BASE}/2026-11-25-scene-sample-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
