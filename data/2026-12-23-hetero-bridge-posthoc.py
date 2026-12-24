"""Posthoc accounting for 2026-12-23 hetero-bridge bench: per-cell table,
per-side grouping by (rot, g_act), AND-rule check, P1-P7 verdicts."""
import json, statistics, sys

SRC = sys.argv[1]
OUT = sys.argv[2]
D = json.load(open(SRC))
EXT_OLD = {"r13|min": 8, "r13|mid": 11, "r15|min": 9, "r15|mid": 13}
T = {"min": 6, "mid": 4}

extent = {}
for k, v in D["extent_alone"].items():
    extent[k] = {"median": statistics.median(v["half_extent_x"]), "all": v["half_extent_x"],
                 "old": EXT_OLD[k], "match": statistics.median(v["half_extent_x"]) == EXT_OLD[k]}

cells = []
equiv_exceptions = 0
total_trials = 0
for key, c in D["cells"].items():
    r = int(key.split("|")[0][1:])
    eL = extent[f"r{r}|{c['rot_left']}"]["median"]; eR = extent[f"r{r}|{c['rot_right']}"]["median"]
    gaL = c["g"] + (r - eL); gaR = c["g"] + (r - eR)
    pred_full = 1.0 if (gaL <= T[c["rot_left"]] and gaR <= T[c["rot_right"]]) else 0.0
    pred_lb = 1.0 if gaL <= T[c["rot_left"]] else 0.0
    pred_rb = 1.0 if gaR <= T[c["rot_right"]] else 0.0
    for t in c["trials"]:
        total_trials += 1
        if t["merged_both"] != (t["left_bridge"] and t["right_bridge"]):
            equiv_exceptions += 1
    cells.append({"cell": key, "r": r, "order": f"{c['rot_left']}-{c['rot_right']}", "g": c["g"],
                  "g_act_left": gaL, "g_act_right": gaR,
                  "merged": c["merged_both_rate"], "lb": c["left_bridge_rate"], "rb": c["right_bridge_rate"],
                  "pred_full": pred_full, "pred_lb": pred_lb, "pred_rb": pred_rb,
                  "full_match": c["merged_both_rate"] == pred_full,
                  "lb_match": c["left_bridge_rate"] == pred_lb,
                  "rb_match": c["right_bridge_rate"] == pred_rb})

# per-side grouping: (rot, g_act) -> bridge rates seen
side = {}
for c in cells:
    for s, ga, rate in (("L", c["g_act_left"], c["lb"]), ("R", c["g_act_right"], c["rb"])):
        rot = c["order"].split("-")[0 if s == "L" else 1]
        side.setdefault(f"{rot}|gact={int(ga)}", set()).add(rate)

partial = [c["cell"] for c in cells if any(v not in (0.0, 1.0) for v in (c["merged"], c["lb"], c["rb"]))]
order_ok = True
for r in (13, 15):
    for g in range(6):
        a = next(c for c in cells if c["r"] == r and c["g"] == g and c["order"] == "min-mid")
        b = next(c for c in cells if c["r"] == r and c["g"] == g and c["order"] == "mid-min")
        if a["merged"] != b["merged"] or a["lb"] != b["rb"] or a["rb"] != b["lb"]:
            order_ok = False

out = {"extent": extent, "cells": cells, "side_grouping": {k: sorted(v) for k, v in sorted(side.items())},
       "total_trials": total_trials, "equiv_exceptions": equiv_exceptions,
       "partial_cells": partial, "order_invariance": order_ok,
       "and_full_match_cells": sum(c["full_match"] for c in cells),
       "lb_match_cells": sum(c["lb_match"] for c in cells),
       "rb_match_cells": sum(c["rb_match"] for c in cells), "n_cells": len(cells)}
json.dump(out, open(OUT, "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
