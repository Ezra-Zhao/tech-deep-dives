#!/usr/bin/env python3
"""事后分析：复刻门校验 + 残片过线逐例归因汇总。"""
import json, pathlib
from collections import Counter, defaultdict
D = pathlib.Path(__file__).parent
new = json.loads((D / "2026-12-28-fragment-attribution-bench.json").read_text())
old = json.loads((D / "2026-12-18-closure-point-bench.json").read_text())

# ---- replication gate: 40 cells true/radius leaks vs 2026-12-18 ----
rep = {"cells": 0, "match": 0, "mismatch": []}
for sk, entry in new["curve"].items():
    for mk, cell in entry.items():
        o = old["curve"][sk][mk]["cluttered"]
        rep["cells"] += 1
        ok = (cell["true_sub_leak"] == o["pass_true_subfloor"]["passed"]
              and cell["radius_sub_leak"] == o["pass_radius_subfloor"]["passed"])
        if ok:
            rep["match"] += 1
        else:
            rep["mismatch"].append({"s": sk, "m": mk, "new": [cell["true_sub_leak"], cell["radius_sub_leak"]],
                                    "old": [o["pass_true_subfloor"]["passed"], o["pass_radius_subfloor"]["passed"]]})

# ---- clean bud recall / baseline per scale ----
baselines = {}
for sk, entry in new["curve"].items():
    baselines[sk] = entry["m=0.0"]["clean_bud_recall"]

# ---- platform cells: recall >= baseline, group by effective floor ----
def is_platform(sk, mk, cell):
    return cell["clean_bud_recall"] >= baselines[sk] - 1e-9

platform_events = []  # (s, m, floor, event)
all_events = []
for sk, entry in new["curve"].items():
    s = float(sk.split("=")[1])
    for mk, cell in entry.items():
        m = float(mk.split("=")[1])
        for ev in cell["events"]:
            rec = dict(ev, s=s, m=m, floor=cell["floor"])
            all_events.append(rec)
            if is_platform(sk, mk, cell) and ev["stratum"] == "subfloor":
                platform_events.append(rec)

# platform subfloor events per (s, floor)
plat_by_sf = defaultdict(list)
for rec in platform_events:
    plat_by_sf[(rec["s"], rec["floor"])].append(rec)

def ident(rec):
    return (rec["seed"], rec["idx"])

summary = {"replication": rep, "baselines": baselines}

# distinct individuals on platform cells (subfloor only)
plat_ids = sorted(set(ident(r) for r in platform_events))
summary["platform_subfloor_event_rows"] = len(platform_events)
summary["platform_distinct_individuals"] = [
    {"seed": sd, "idx": ix} for sd, ix in plat_ids]

# per individual: in which (s,floor) platform cells, and full detail from master
master = {}
for seed, items in new["items_master"].items():
    for it in items:
        master[(int(seed), it["idx"])] = it
ind_detail = {}
for sd, ix in plat_ids:
    it = master[(sd, ix)]
    cells = sorted(set((r["s"], r["floor"]) for r in platform_events if ident(r) == (sd, ix)))
    diag = {sk: new["diag_m0"][sk][str(sd)][str(ix)] for sk in new["diag_m0"]}
    ind_detail[f"{sd}#{ix}"] = {
        "item": {k: it[k] for k in ("r", "shape", "colour", "nominal_area", "cx", "cy",
                                    "dist_nearest_gt", "dist_nearest_clutter", "edge_margin")},
        "platform_cells": cells, "diag_m0": diag,
        "n_platform_s_values": len(set(c[0] for c in cells))}
summary["individuals"] = ind_detail

# true vs radius-only split on platform cells per scale
per_scale = {}
for sk in new["curve"]:
    s = float(sk.split("=")[1])
    evs = [r for r in platform_events if r["s"] == s]
    per_scale[sk] = {
        "event_rows": len(evs),
        "distinct": len(set(ident(r) for r in evs)),
        "true_nominal_lt120": len(set(ident(r) for r in evs if r["nominal_area"] < 120)),
        "radius_only_ge120": len(set(ident(r) for r in evs if r["nominal_area"] >= 120)),
        "ids": sorted(set(f"{r['seed']}#{r['idx']}" for r in evs))}
summary["platform_per_scale"] = per_scale

# composition of platform distinct individuals
comp = {}
ids_items = [master[i] for i in plat_ids]
for dim in ("r", "shape", "colour", "seed"):
    comp[dim] = dict(Counter(str(it[dim]) for it in ids_items))
summary["platform_composition_distinct"] = comp

# all-cells: subfloor leaks by radius (any floor), r=3 check
sub_all = [r for r in all_events if r["stratum"] == "subfloor"]
summary["all_cells_subfloor_event_rows"] = len(sub_all)
summary["all_cells_by_radius"] = dict(Counter(str(r["r"]) for r in sub_all))
summary["all_cells_distinct_by_radius"] = {
    str(r): len(set(ident(x) for x in sub_all if x["r"] == r)) for r in (3, 4, 5, 6)}
summary["r3_events"] = [r for r in sub_all if r["r"] == 3][:20]

# how many distinct individuals ever leak (subfloor, any cell) and their scale span
ever = defaultdict(set)
for r in sub_all:
    ever[ident(r)].add(r["s"])
summary["ever_leak_distinct"] = len(ever)
summary["ever_leak_scale_span"] = dict(Counter(len(v) for v in ever.values()))

# non-subfloor event composition for context (mid/large/control pass at deep scales is by design)
other = [r for r in all_events if r["stratum"] != "subfloor"]
summary["all_cells_other_event_rows"] = len(other)
summary["all_cells_other_by_stratum"] = dict(Counter(r["stratum"] for r in other))

out = D / "2026-12-28-fragment-attribution-posthoc.json"
out.write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(json.dumps({"replication": rep, "baselines": baselines,
                  "platform_distinct": len(plat_ids),
                  "per_scale": per_scale,
                  "composition": comp,
                  "all_by_radius": summary["all_cells_by_radius"],
                  "distinct_by_radius": summary["all_cells_distinct_by_radius"],
                  "ever_leak_distinct": summary["ever_leak_distinct"],
                  "scale_span": summary["ever_leak_scale_span"]}, ensure_ascii=False, indent=2))
for k, v in ind_detail.items():
    print(k, v["item"], "cells:", v["platform_cells"], "diag:", v["diag_m0"])
