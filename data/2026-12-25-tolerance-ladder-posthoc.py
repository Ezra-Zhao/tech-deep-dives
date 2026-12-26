#!/usr/bin/env python3
"""存档重算：三份 bench 逐格拼全表，算漏放容忍阶梯(t=0/1/2, 每口径/合计)
与召回容忍阶梯(delta=0..3 花苞)，及交叉表与刚性账。"""
import json, pathlib
D = pathlib.Path(__file__).parent
SRC = {
 "2026-11-19": "2026-11-19-downscale-margin-bench.json",
 "2026-12-04": "2026-12-04-deepdown-band-bench.json",
 "2026-12-18": "2026-12-18-closure-point-bench.json",
}
cells = {}  # (s,m) -> dict
overlap_check = []
for tag, fn in SRC.items():
    b = json.load(open(D/fn))
    for sk, sv in b["curve"].items():
        s = float(sk.split("=")[1])
        for mk, cv in sv.items():
            m = float(mk.split("=")[1])
            k = round(cv["clean"]["bud_recall"] * 76)
            rec = dict(floor=cv["floor"],
                       bud_recall=k / 76, bud_tp=k,
                       true_leak=cv["cluttered"]["pass_true_subfloor"]["passed"],
                       radius_leak=cv["cluttered"]["pass_radius_subfloor"]["passed"])
            key = (s, m)
            if key in cells:
                same = all(cells[key][k] == rec[k] for k in rec)
                overlap_check.append(dict(s=s, m=m, prev=cells[key], new=rec, match=same, src=tag))
            else:
                cells[key] = rec
scales = sorted({s for s, _ in cells}, reverse=True)
margins = sorted({m for _, m in cells})
base = {s: cells[(s, 0.0)]["bud_recall"] for s in scales}
NB = 76

def band(feas):
    return [min(feas), max(feas)] if feas else None

def compute(t, mode, delta):
    out = {}
    for s in scales:
        feas = []
        for m in margins:
            c = cells[(s, m)]
            recall_ok = c["bud_recall"] >= base[s] - delta / NB - 1e-12
            if mode == "per":
                leak_ok = c["true_leak"] <= t and c["radius_leak"] <= t
            else:
                leak_ok = (c["true_leak"] + c["radius_leak"]) <= t
            if recall_ok and leak_ok:
                feas.append(m)
        out[s] = dict(base=base[s], feasible=feas, band=band(feas),
                      baseline_collapsed=base[s] < 0.5)
    return out

result = {"overlap_all_match": all(o["match"] for o in overlap_check),
          "n_overlap_cells": len(overlap_check),
          "scales": scales, "margins": margins,
          "cells": {f"s={s}|m={m}": cells[(s, m)] for s in scales for m in margins},
          "leak_ladder_per": {}, "leak_ladder_total": {}, "recall_ladder": {},
          "cross_deep": {}, "rigidity": {}}
for t in (0, 1, 2):
    result["leak_ladder_per"][t] = compute(t, "per", 0)
    result["leak_ladder_total"][t] = compute(t, "total", 0)
for dlt in (0, 1, 2, 3):
    result["recall_ladder"][dlt] = compute(0, "per", dlt)
# 交叉表: 深档 s<=0.22, t 每口径 x delta, 带存在性
for s in scales:
    if s <= 0.22 + 1e-9:
        result["cross_deep"][s] = {
            f"t={t},d={d}": compute(t, "per", d)[s]["band"] for t in (0, 1, 2) for d in (0, 1, 2, 3)}
# 刚性账: 单独被挡格数 (在全 130 格上)
blocked_by_leak_only = blocked_by_recall_only = blocked_by_both = feasible_D = 0
for s in scales:
    for m in margins:
        c = cells[(s, m)]
        r_ok = c["bud_recall"] >= base[s] - 1e-12
        l_ok = c["true_leak"] == 0 and c["radius_leak"] == 0
        if r_ok and l_ok: feasible_D += 1
        elif r_ok and not l_ok: blocked_by_leak_only += 1
        elif l_ok and not r_ok: blocked_by_recall_only += 1
        else: blocked_by_both += 1
result["rigidity"] = dict(feasible_D=feasible_D, blocked_by_leak_only=blocked_by_leak_only,
                          blocked_by_recall_only=blocked_by_recall_only, blocked_by_both=blocked_by_both)
# 阶梯增量: 每抬一级新救回格数
def feas_set(tab, key):
    return {(s, m) for s in scales for m in tab[key][s]["feasible"]}
lp = [feas_set(result["leak_ladder_per"], t) for t in (0, 1, 2)]
lt = [feas_set(result["leak_ladder_total"], t) for t in (0, 1, 2)]
rl = [feas_set(result["recall_ladder"], d) for d in (0, 1, 2, 3)]
result["ladder_gains"] = dict(
    leak_per=[len(lp[i+1]-lp[i]) for i in range(2)], leak_per_new=sorted(map(list, lp[2]-lp[1])),
    leak_total=[len(lt[i+1]-lt[i]) for i in range(2)],
    recall=[len(rl[i+1]-rl[i]) for i in range(3)], recall_new_all=sorted(map(list, rl[3]-rl[0])))
json.dump(result, open(D/"2026-12-25-tolerance-ladder-posthoc.json", "w"), indent=1, ensure_ascii=False)
print("overlap", result["overlap_all_match"], result["n_overlap_cells"])
print("rigidity", result["rigidity"])
print("gains", result["ladder_gains"]["leak_per"], result["ladder_gains"]["leak_total"], result["ladder_gains"]["recall"])
for name, tab in (("per", result["leak_ladder_per"]), ("total", result["leak_ladder_total"])):
    for t in (0, 1, 2):
        print(name, t, {s: tab[t][s]["band"] for s in scales})
for d in (0, 1, 2, 3):
    print("recall", d, {s: result["recall_ladder"][d][s]["band"] for s in scales if result["recall_ladder"][d][s]["band"] != result["recall_ladder"][0][s]["band"]}, "new", sorted(map(list, rl[d]-rl[0])))
print("cross")
for s, row in result["cross_deep"].items():
    print(s, row)
print("leak_per t2 new cells:", result["ladder_gains"]["leak_per_new"])
