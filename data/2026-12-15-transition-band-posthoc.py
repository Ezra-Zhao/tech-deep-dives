"""Posthoc aggregation for 2026-12-15 transition-band bench."""
import json, statistics, sys
from collections import defaultdict

SRC = sys.argv[1]
OUT = sys.argv[2]
D = json.load(open(SRC))

def pool(cells):
    n = sum(c["n"] for c in cells); k = sum(round(c["merged_both_rate"] * c["n"]) for c in cells)
    return {"n": n, "merged": k, "rate": round(k / n, 4) if n else None}

res = {}
# extent alone medians
ext = {}
for key, v in D["extent_alone"].items():
    ext[key] = {"half_extent_median": statistics.median(v["half_extent_x"]),
                "half_extents": v["half_extent_x"],
                "area_median": statistics.median([a for a in v["areas"] if a is not None])}
res["extent"] = ext

# Arm A pooled by (r, g) and by (r, g in {1,2})
A = defaultdict(list)
for key, c in D["armA"].items():
    r = int(key.split("|")[0][1:]); A[(r, c["g"])].append(c)
res["armA_by_g"] = {f"r{r}|g={g}": pool(cs) for (r, g), cs in sorted(A.items())}
for r in (11, 15):
    res["armA_by_g"][f"r{r}|g=1-2"] = pool(A[(r, 1)] + A[(r, 2)])
    res["armA_by_g"][f"r{r}|all"] = pool(A[(r, 0)] + A[(r, 1)] + A[(r, 2)])
res["armA_diff_g0"] = round(res["armA_by_g"]["r11|g=0"]["rate"] - res["armA_by_g"]["r15|g=0"]["rate"], 4)
res["armA_diff_g12"] = round(res["armA_by_g"]["r11|g=1-2"]["rate"] - res["armA_by_g"]["r15|g=1-2"]["rate"], 4)

# Arm B pooled by (r, mode) over g, and by (r, mode, g)
B = defaultdict(list)
for key, c in D["armB"].items():
    r = int(key.split("|")[0][1:]); B[(r, c["mode"])].append(c); B[(r, c["mode"], c["g"])].append(c)
res["armB_by_mode"] = {f"r{r}|{m}": pool(B[(r, m)]) for r in (11, 15) for m in ("min", "mid", "max")}
res["armB_by_mode_g"] = {f"r{r}|{m}|g={g}": pool(B[(r, m, g)]) for r in (11, 15) for m in ("min", "mid", "max") for g in (0, 1, 2)}
res["armB_diff_by_mode"] = {m: round(res["armB_by_mode"][f"r11|{m}"]["rate"] - res["armB_by_mode"][f"r15|{m}"]["rate"], 4) for m in ("min", "mid", "max")}

# P6: g_act bins using measured median half-extent
def gact_bin(g_act):
    return "<=0.5" if g_act <= 0.5 else ("0.5-3.5" if g_act <= 3.5 else ">3.5")
bins = defaultdict(list)
for key, c in D["armB"].items():
    r = int(key.split("|")[0][1:]); mode = c["mode"]
    rot = {"min": 0, "mid": 45, "max": 90}[mode]
    he = ext[f"r{r}|rot{rot}"]["half_extent_median"]
    g_act = c["g"] + (r - he)
    bins[gact_bin(g_act)].append((f"r{r}|{mode}|g={c['g']}", g_act, c))
res["p6_bins"] = {}
for b, lst in sorted(bins.items()):
    rates = []
    detail = []
    for name, ga, c in lst:
        rates.append(c["merged_both_rate"]); detail.append({"cell": name, "g_act": round(ga, 2), "rate": c["merged_both_rate"], "n": c["n"]})
    res["p6_bins"][b] = {"max_rate_spread": round(max(rates) - min(rates), 4) if rates else None, "cells": detail}

# Posthoc (not preregistered): step check at g_act 6/7 across all arm-B cells
step = []
for key, c in D["armB"].items():
    r = int(key.split("|")[0][1:]); rot = {"min": 0, "mid": 45, "max": 90}[c["mode"]]
    he = ext[f"r{r}|rot{rot}"]["half_extent_median"]
    g_act = c["g"] + (r - he)
    step.append({"cell": key, "g_act": round(g_act, 2), "rate": c["merged_both_rate"],
                 "step_pred": 1.0 if g_act <= 6 else 0.0})
res["p6_step_posthoc"] = {"cells": step,
                          "matches": sum(1 for s in step if s["rate"] == s["step_pred"]),
                          "total": len(step),
                          "note": "posthoc only: merged iff g_act<=6 in all cells"}

json.dump(res, open(OUT, "w"), indent=2, ensure_ascii=False)
print(json.dumps(res, indent=2, ensure_ascii=False))
