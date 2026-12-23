"""Posthoc for 2026-12-22 g_act step retest: extents, g_act grouping,
replication vs 2026-12-15 arm B, preregistered prediction checks."""
import json, statistics, sys

BENCH = sys.argv[1]
OLD = sys.argv[2]
OUT = sys.argv[3]

d = json.load(open(BENCH))
old = json.load(open(OLD))

ext = {}
for k, v in d["extent_alone"].items():
    ext[k] = {"half_extent_median": statistics.median(v["half_extent_x"]),
              "half_extents": v["half_extent_x"],
              "area_median": statistics.median(v["areas"])}

cells = []
for key, c in d["cells"].items():
    r = int(key.split("|")[0][1:])
    mode = key.split("|")[1]
    rot = 0 if mode == "min" else 45
    e = ext[f"r{r}|rot{rot}"]["half_extent_median"]
    g_act = c["g"] + (r - e)
    cells.append({"cell": key, "r": r, "mode": mode, "g": c["g"], "G": c["G"],
                  "extent": e, "g_act": g_act, "rate": c["merged_both_rate"], "n": c["n"]})

by_gact = {}
for c in cells:
    by_gact.setdefault(c["g_act"], []).append(c)
gact_table = {str(k): {"cells": len(v), "rates": sorted(set(c["rate"] for c in v)),
                       "all_one": all(c["rate"] == 1.0 for c in v),
                       "all_zero": all(c["rate"] == 0.0 for c in v)}
              for k, v in sorted(by_gact.items())}

by_nominal_g = {}
for c in cells:
    by_nominal_g.setdefault(c["g"], []).append(c["rate"])
nominal_spread = {str(g): {"min": min(v), "max": max(v), "spread": round(max(v) - min(v), 4)}
                  for g, v in sorted(by_nominal_g.items())}

# replication vs 2026-12-15 arm B overlapping cells
rep = {}
for key, c in d["cells"].items():
    r_parse = int(key.split("|")[0][1:])
    if c["g"] <= 2 and r_parse in (11, 15):
        old_rate = old["armB"][key]["merged_both_rate"]
        rep[key] = {"new": c["merged_both_rate"], "old": old_rate,
                    "match": c["merged_both_rate"] == old_rate}
rep_all_match = all(v["match"] for v in rep.values())

old_ext = {"r11|rot0": 7, "r11|rot45": 10, "r15|rot0": 9, "r15|rot45": 13}
ext_rep = {k: {"new": ext[k]["half_extent_median"], "old": v,
               "match": ext[k]["half_extent_median"] == v} for k, v in old_ext.items()}

combos = {}
for c in cells:
    combos.setdefault(f"r{c['r']}|{c['mode']}", []).append(c)
bracket = {}
for name, cs in combos.items():
    merged = [c["g_act"] for c in cs if c["rate"] == 1.0]
    unmerged = [c["g_act"] for c in cs if c["rate"] == 0.0]
    partial = [c["g_act"] for c in cs if 0.0 < c["rate"] < 1.0]
    bracket[name] = {"max_merged_gact": max(merged) if merged else None,
                     "min_unmerged_gact": min(unmerged) if unmerged else None,
                     "partial_gact": partial,
                     "offset": cs[0]["r"] - cs[0]["extent"]}

partial_cells = [c["cell"] for c in cells if 0.0 < c["rate"] < 1.0]
step_ok_le6 = all(c["rate"] == 1.0 for c in cells if c["g_act"] <= 6)
step_ok_ge7 = all(c["rate"] == 0.0 for c in cells if c["g_act"] >= 7)
viol_le6 = [c["cell"] for c in cells if c["g_act"] <= 6 and c["rate"] != 1.0]
viol_ge7 = [c["cell"] for c in cells if c["g_act"] >= 7 and c["rate"] != 0.0]

out = {"extent": ext, "extent_replication": ext_rep,
       "cells": cells, "by_gact": gact_table, "by_nominal_g_spread": nominal_spread,
       "replication_vs_20261215": rep, "replication_all_match": rep_all_match,
       "bracket_by_combo": bracket, "partial_cells": partial_cells,
       "step_le6_all_merged": step_ok_le6, "step_ge7_all_unmerged": step_ok_ge7,
       "violations_le6": viol_le6, "violations_ge7": viol_ge7}
with open(OUT, "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
