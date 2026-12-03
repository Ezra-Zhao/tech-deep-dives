"""Posthoc for green-bridge bench: per-cell pair outcomes, monotonicity,
symmetry, prediction verdicts. Reads bench JSON, writes posthoc JSON."""
import json, sys
from collections import defaultdict
import statistics as st

SRC = sys.argv[1]; OUT = sys.argv[2]
R = json.load(open(SRC))
trials = R["trials"]
cells = defaultdict(list)
for t in trials: cells[(t["pair"], t["G"], t["rc"])].append(t)

def rate(ts, pred): return round(sum(1 for t in ts if pred(t))/len(ts), 3) if ts else None

cell_sum = {}
for k, ts in sorted(cells.items()):
    pair, G, rc = k
    hosts = [h for t in ts for h in t["hosts"]]
    cell_sum[f"{pair}|G{G}|rc{rc}"] = {
        "n": len(ts), "dc_pair": ts[0]["dc_pair"],
        "pair_outcomes": {o: sum(1 for t in ts if t["pair_outcome"]==o) for o in ["both_correct","one_lost","both_lost","any_migrated"]},
        "both_lost_rate": rate(ts, lambda t: t["pair_outcome"]=="both_lost"),
        "host_lost_rate": round(sum(1 for h in hosts if h["outcome"]=="lost")/len(hosts),3),
        "host_migrated_rate": round(sum(1 for h in hosts if h["outcome"]=="migrated")/len(hosts),3),
        "shared_rate": rate(ts, lambda t: t["shared_contour"]==1),
        "area_ratio_median": round(st.median([h["area_ratio"] for h in hosts if h["area_ratio"] is not None]),3) if any(h["area_ratio"] is not None for h in hosts) else None,
        "fp_mean": round(st.mean([t["fp"] for t in ts]),3),
        "tp_total": sum(t["tp"] for t in ts), "fp_total": sum(t["fp"] for t in ts), "fn_total": sum(t["fn"] for t in ts),
        "lost_first": round(sum(1 for t in ts if t["hosts"][0]["outcome"]=="lost")/len(ts),3),
        "lost_second": round(sum(1 for t in ts if t["hosts"][1]["outcome"]=="lost")/len(ts),3),
    }

# P1: shared at G>=8
shared_ge8 = [(k,v["shared_rate"]) for k,v in cell_sum.items() if int(k.split("|")[1][1:])>=8]
p1 = {"max_shared_rate_Gge8": max(v for _,v in shared_ge8), "cells_nonzero": [k for k,v in shared_ge8 if v>0],
      "shared_G0": {k:v["shared_rate"] for k,v in cell_sum.items() if "|G0|" in k}}
# P2 bud both_lost deep vs unreachable
p2_deep = {k:v["both_lost_rate"] for k,v in cell_sum.items() if k.startswith("bud") }
# P5 monotonicity bud host_lost by G for each rc, and by rc for each G
mono = {}
for rc in [18,30,42]:
    seq = [(G, cell_sum[f"bud|G{G}|rc{rc}"]["host_lost_rate"]) for G in [48,40,32,24,16,8,0]]
    mono[f"rc{rc}_by_G_desc"] = seq
for G in [0,8,16,24,32,40,48]:
    seq = [(rc, cell_sum[f"bud|G{G}|rc{rc}"]["host_lost_rate"]) for rc in [18,30,42]]
    mono[f"G{G}_by_rc_asc"] = seq
def violations(seq, tol=0.06):
    return [(seq[i], seq[i+1]) for i in range(len(seq)-1) if seq[i+1][1] < seq[i][1]-tol]
mono_viol = {k: violations(v) for k,v in mono.items()}
# P6 symmetry max diff
p6 = {"max_lr_lost_diff": max(abs(v["lost_first"]-v["lost_second"]) for v in cell_sum.values()),
      "cells_over_0.17": [k for k,v in cell_sum.items() if abs(v["lost_first"]-v["lost_second"])>0.17]}
# bloom deepest
p3 = {k: cell_sum[k] for k in ["bloom|G0|rc42","bud|G0|rc42"]}
# totals
tot = {"n_trials": len(trials),
       "fp_by_pair": {p: sum(t["fp"] for t in trials if t["pair"]==p) for p in ["bud","bloom"]},
       "both_lost_by_pair": {p: sum(1 for t in trials if t["pair"]==p and t["pair_outcome"]=="both_lost") for p in ["bud","bloom"]}}

out = {"cells": cell_sum, "P1": p1, "P2_bud_both_lost": p2_deep, "P3_deepest": p3,
       "P5_mono": mono, "P5_violations": mono_viol, "P6": p6, "totals": tot}
json.dump(out, open(OUT,"w"), ensure_ascii=False, indent=1)
print(json.dumps({"totals":tot,"P1":p1,"P6":p6,"P5_violations":mono_viol}, ensure_ascii=False, indent=1))
