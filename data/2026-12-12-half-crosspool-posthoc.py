"""Posthoc summary for 2026-12-12 half-crosspool bench. Common band = s in
[0.12, 0.8] excluding the s=0.5 calibration scale (11 points), same as the
2026-11-29 article. Checks prereg predictions P1-P6."""
import json

BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
d = json.load(open(f"{BASE}/2026-12-12-half-crosspool-bench.json"))
BAND = [s for s in d["scales"] if 0.12 <= s <= 0.8 and s != 0.5]
ARMS = ["old", "cross", "semi_k1", "semi_k2", "semi_k3", "own_k1", "own_k2", "own_k3", "own_full"]

def stats(app, arm):
    es = [p[f"err_{arm}"] for p in app["points"] if p["s"] in BAND and p[f"err_{arm}"] is not None]
    return {"mae": round(sum(abs(e) for e in es) / len(es) * 100, 2),
            "mean_signed": round(sum(es) / len(es) * 100, 2),
            "bad": sum(1 for e in es if abs(e) > 0.10), "n": len(es)}

out = {"band": BAND, "apps": []}
for app in d["applications"]:
    row = {"target": app["target"], "estimator": app["estimator"], "arm_refs": app["arm_refs"]}
    for arm in ARMS:
        row[arm] = stats(app, arm)
    out["apps"].append(row)

def cnt(fn):
    return sum(1 for r in out["apps"] if fn(r))

checks = {}
checks["P1_semi1_shift_lt_cross"] = cnt(lambda r: abs(r["semi_k1"]["mean_signed"]) < abs(r["cross"]["mean_signed"]))
mono = 0
for r in out["apps"]:
    ms = [r[f"semi_k{k}"]["mae"] for k in (1, 2, 3)]
    if ms[1] <= ms[0] + 0.1 and ms[2] <= ms[1] + 0.1:
        mono += 1
checks["P2_semi_mae_monotone"] = mono
checks["P3_semi3_within_1.5_of_ownfull"] = cnt(lambda r: abs(r["semi_k3"]["mae"] - r["own_full"]["mae"]) <= 1.5)
def signflip(r, arm):
    return (r[arm]["mean_signed"] > 0) != (r["own_full"]["mean_signed"] > 0)
checks["P4_cross_signflips"] = cnt(lambda r: signflip(r, "cross"))
checks["P4_semi3_signflips"] = cnt(lambda r: signflip(r, "semi_k3"))
checks["P5_ownk1_better_than_cross"] = cnt(lambda r: r["own_k1"]["mae"] < r["cross"]["mae"])
# P6: RAW s=1.0 errors under old/cross/semi_k3/own_full, both pools
p6 = []
for app in d["applications"]:
    if app["estimator"] != "raw":
        continue
    p1 = [p for p in app["points"] if p["s"] == 1.0][0]
    for arm in ("old", "cross", "semi_k3", "own_full"):
        p6.append({"target": app["target"], "arm": arm, "err": p1[f"err_{arm}"]})
checks["P6_raw_s1_all_below_-0.40"] = all(x["err"] < -0.40 for x in p6)
out["checks"] = checks
out["p6_detail"] = p6
json.dump(out, open(f"{BASE}/2026-12-12-half-crosspool-posthoc.json", "w"), indent=2, ensure_ascii=False)
for r in out["apps"]:
    print(r["target"], r["estimator"],
          {a: (r[a]["mae"], r[a]["mean_signed"], r[a]["bad"]) for a in ARMS})
print(json.dumps(checks, indent=1))
print("P6 range:", min(x["err"] for x in p6), max(x["err"] for x in p6))
