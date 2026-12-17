"""Posthoc for 2026-12-16 bite-threshold bench: dc*/bite* per curve,
function-form discrimination per prereg P3, cross-rc ranges, band widths."""
import json, math
import numpy as np

D = json.load(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-16-bite-threshold-bench.json"))
cells = D["cells"]
out = {"curves": {}, "alone": D["alone"]}
total_fp = 0.0; total_mig = 0.0; n_trials = 0
for r in D["radii"]:
    for rc in D["rcs"]:
        cs = [c for k, c in cells.items() if k.startswith(f"bud_r{r}|rc={rc}|")]
        cs.sort(key=lambda c: c["dc"])
        lost = {c["dc"]: c["lost_frag_rate"] for c in cs}
        full = [dc for dc, v in lost.items() if v == 1.0]
        dc_star = max(full) if full else None
        trans = [dc for dc, v in lost.items() if 0 < v < 1]
        zero = [dc for dc, v in lost.items() if v == 0.0]
        dc_safe = min(zero) if zero else None
        bite_star = (r + rc - dc_star) if dc_star is not None else None
        out["curves"][f"r{r}|rc={rc}"] = {
            "dc_star": dc_star, "bite_star": bite_star,
            "dc_safe": dc_safe,
            "transition_dcs": trans,
            "transition_width_dc_span": (max(trans) - min(trans) + 1) if trans else 0,
            "n_cells": len(cs),
            "lost_by_dc": {str(k): v for k, v in sorted(lost.items())}}
        for c in cs:
            total_fp += c["fp_mean"] * c["n"]; total_mig += c["migrated_frag_rate"] * c["n"]; n_trials += c["n"]
out["totals"] = {"trials": n_trials, "fp_total": total_fp, "migrated_weighted": total_mig}

# bite* per radius (median across rc) + cross-rc range
bite_by_r = {}
for r in D["radii"]:
    bs = [out["curves"][f"r{r}|rc={rc}"]["bite_star"] for rc in D["rcs"]]
    bite_by_r[str(r)] = {"by_rc": bs, "median": float(np.median(bs)), "range": max(bs) - min(bs)}
out["bite_by_radius"] = bite_by_r

rs = np.array(D["radii"], dtype=float)
bm = np.array([bite_by_r[str(int(r))]["median"] for r in rs])
ratios = bm / (2 * rs)
out["form_checks"] = {"bite_median": bm.tolist(), "ratio_to_diameter": ratios.tolist(),
                      "ratio_range": float(ratios.max() - ratios.min())}
# linear fit bite ~ r
A = np.vstack([rs, np.ones_like(rs)]).T
slope, intercept = np.linalg.lstsq(A, bm, rcond=None)[0]
resid = bm - (slope * rs + intercept)
out["form_checks"]["linear_r"] = {"slope": float(slope), "intercept": float(intercept), "residuals": resid.tolist(), "max_abs_resid": float(np.abs(resid).max())}
# floor-ratio fit
fr = np.array([D["alone"][str(int(r))]["area_median"] / 120.0 for r in rs])
A2 = np.vstack([fr, np.ones_like(fr)]).T
s2, i2 = np.linalg.lstsq(A2, bm, rcond=None)[0]
resid2 = bm - (s2 * fr + i2)
out["form_checks"]["floor_ratio"] = {"floor_ratios": fr.tolist(), "slope": float(s2), "intercept": float(i2), "residuals": resid2.tolist(), "max_abs_resid": float(np.abs(resid2).max())}
# also per-rc linear fits for robustness
out["form_checks"]["per_rc"] = {}
for j, rc in enumerate(D["rcs"]):
    b = np.array([bite_by_r[str(int(r))]["by_rc"][j] for r in rs], dtype=float)
    sl, ic = np.linalg.lstsq(A, b, rcond=None)[0]
    out["form_checks"]["per_rc"][str(rc)] = {"bite": b.tolist(), "slope": float(sl), "intercept": float(ic), "residuals": (b - (sl * rs + ic)).tolist()}
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-16-bite-threshold-posthoc.json", "w"), indent=2, ensure_ascii=False)
for k, v in out["curves"].items():
    print(k, "dc*=", v["dc_star"], "bite*=", v["bite_star"], "safe=", v["dc_safe"], "trans=", v["transition_dcs"])
print("totals", out["totals"])
print("bite_by_r", json.dumps(bite_by_r))
print("form", json.dumps(out["form_checks"], indent=1))
