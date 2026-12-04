"""Posthoc for 2026-12-03 small-bud extinction bench: extinction lines,
transition bands, P1-P6 verdicts. Reads bench JSON only."""
import json

B = json.load(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-03-smallbud-extinction-bench.json"))
cells = B["cells"]
alone = B["alone"]
out = {"alone": {}, "lines": {}, "verdicts": {}}

for r in ("11", "15"):
    a = alone[r]
    out["alone"][r] = {"area_median": a["area_median"], "floor_ratio": round(a["area_median"] / 120, 4),
                       "mask_px_median": a["mask_px_median"]}

def curve(r, rc):
    cs = [(v["dc"], v) for k, v in cells.items() if k.startswith(f"bud_r{r}|rc={rc}|")]
    return sorted(cs)

lines = {}
for r in (11, 15):
    for rc in (12, 24, 36):
        cs = curve(r, rc)
        full = [dc for dc, v in cs if v["lost_frag_rate"] == 1.0]
        trans = [dc for dc, v in cs if 0 < v["lost_frag_rate"] < 1.0]
        safe = [dc for dc, v in cs if v["lost_frag_rate"] == 0.0]
        dc_star = max(full) if full else None
        dc_safe = min(safe) if safe else None
        lines[f"r{r}|rc{rc}"] = {
            "dc_star": dc_star, "transition_dcs": trans, "dc_safe": dc_safe,
            "bite_star": (r + rc - dc_star) if dc_star is not None else None,
            "curve": {str(dc): {"lost": v["lost_frag_rate"], "ar": v["area_ratio_median"],
                                "mr": v["mask_ratio_median"], "split": v["split_rate"],
                                "mig": v["migrated_frag_rate"], "fp": v["fp_mean"]} for dc, v in cs}}
out["lines"] = lines

# totals
tot_trials = sum(v["n"] for v in cells.values())
tot_fp = sum(v["fp_mean"] * v["n"] for v in cells.values())
tot_mig = sum(v["migrated_frag_rate"] * v["n"] for v in cells.values())
tot_split_cells = sum(1 for v in cells.values() if v["split_rate"] > 0)
out["totals"] = {"trials": tot_trials, "cells": len(cells), "fp_total": tot_fp,
                 "migrated_trials": tot_mig, "cells_with_split": tot_split_cells,
                 "green_alone_all_zero": all(all(x == 0 for x in g["n_contours_ge120"]) for g in B["green_alone"].values())}

# P4: comparable cells dc <= 15+rc (r15 not separated), compare ar medians at same (rc, dc)
viol = 0; comp = 0; worst = None
for rc in (12, 24, 36):
    c11 = {v["dc"]: v for k, v in cells.items() if k.startswith(f"bud_r11|rc={rc}|")}
    c15 = {v["dc"]: v for k, v in cells.items() if k.startswith(f"bud_r15|rc={rc}|")}
    for dc in sorted(set(c11) & set(c15)):
        if dc > 15 + rc:
            continue
        comp += 1
        d = c11[dc]["area_ratio_median"] - c15[dc]["area_ratio_median"]
        if d > 0.03:
            viol += 1
            if worst is None or d > worst[2]:
                worst = (rc, dc, round(d, 4))
out["p4"] = {"comparable": comp, "violations": viol, "worst": worst}

# P3/P6 diffs
diffs = {}
for rc in (12, 24, 36):
    a = lines[f"r11|rc{rc}"]; b = lines[f"r15|rc{rc}"]
    if a["dc_star"] is not None and b["dc_star"] is not None:
        diffs[str(rc)] = {"dc_diff": a["dc_star"] - b["dc_star"],
                          "bite_diff": abs(a["bite_star"] - b["bite_star"]),
                          "dc_star_11": a["dc_star"], "dc_star_15": b["dc_star"],
                          "bite_star_11": a["bite_star"], "bite_star_15": b["bite_star"]}
out["diffs"] = diffs

json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-03-smallbud-extinction-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
