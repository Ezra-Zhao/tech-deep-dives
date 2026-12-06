"""Posthoc factorial decomposition for 2026-12-05 square-tail bench.

- Replication check of arm A against 2026-11-19 published values.
- Factorial main effects / interaction on range and IQR per scale
  (only where all four cells have survivors; extinction scales are
  reported as extinction, not fed into the range decomposition).
- Paired per-item differences A-C (resampling, scaled kernel) and
  A-B (kernel, resampled image).
- Median-level table per arm (translation vs widening separation).
"""
import json
import numpy as np

P = "/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-05-square-tail-factorial-bench.json"
R = json.load(open(P))
out = {}

PUB = {  # 2026-11-19 published (sec 3.4 + posthoc raw accounting)
    "median": {"s=1.0": 109.0, "s=0.5": 86.0, "s=0.3": 77.8},
    "max": {"s=0.8": 121.9},
    "at_or_above_floor": {"s=0.8": 1, "s=0.5": 5, "s=0.4": 1},
}
rep = {}
for kind, tab in PUB.items():
    for sk, want in tab.items():
        got = R["cells"][sk]["A_resamp_scaled"]["square"][
            "median" if kind == "median" else "max" if kind == "max" else "at_or_above_floor"]
        rep[f"{kind}@{sk}"] = {"published": want, "armA": got, "match": got == want}
out["replication_armA"] = rep
out["replication_all_match"] = all(v["match"] for v in rep.values())

ARMS = ["A_resamp_scaled", "B_resamp_fixed7", "C_native_scaled", "D_native_fixed7"]
fact = {}
for sk, cell in R["cells"].items():
    row = {}
    for metric in ("range", "iqr", "std"):
        vals = {a: cell[a]["square"].get(metric) for a in ARMS}
        if any(v is None for v in vals.values()):
            row[metric] = {"cells": vals, "decomposition": None,
                           "note": "at least one cell extinct (missing=16); range decomposition not defined"}
            continue
        a, b, c, d = (vals[x] for x in ARMS)
        resamp = (a + b) / 2 - (c + d) / 2
        kernel = (a + c) / 2 - (b + d) / 2
        inter = (a - b) - (c - d)
        tot = abs(resamp) + abs(kernel)
        row[metric] = {"cells": vals, "resampling_main": round(resamp, 1),
                       "kernel_main": round(kernel, 1), "interaction": round(inter, 1),
                       "resampling_share_pct": None if tot == 0 else round(100 * abs(resamp) / tot, 1),
                       "kernel_share_pct": None if tot == 0 else round(100 * abs(kernel) / tot, 1)}
    row["missing"] = {a: cell[a]["square"]["missing"] for a in ARMS}
    row["median"] = {a: cell[a]["square"].get("median") for a in ARMS}
    row["max"] = {a: cell[a]["square"].get("max") for a in ARMS}
    row["at_or_above_floor"] = {a: cell[a]["square"].get("at_or_above_floor") for a in ARMS}
    fact[sk] = row
out["factorial_squares"] = fact

paired = {}
for sk, cell in R["cells"].items():
    def pdiff(x, y):
        mx = {r["seed_item"]: r["norm"] for r in cell[x]["square_rows"]}
        my = {r["seed_item"]: r["norm"] for r in cell[y]["square_rows"]}
        ds = [abs(mx[k] - my[k]) for k in mx if mx[k] is not None and my.get(k) is not None]
        return {"n_pairs": len(ds), "mean_abs": None if not ds else round(float(np.mean(ds)), 1),
                "max_abs": None if not ds else round(float(np.max(ds)), 1)}
    paired[sk] = {"A_minus_C_resampling": pdiff("A_resamp_scaled", "C_native_scaled"),
                  "A_minus_B_kernel": pdiff("A_resamp_scaled", "B_resamp_fixed7"),
                  "C_minus_D_kernel_native": pdiff("C_native_scaled", "D_native_fixed7")}
out["paired_squares"] = paired

circ = {}
for sk, cell in R["cells"].items():
    circ[sk] = {a: {"range": cell[a]["circle"].get("range"), "max": cell[a]["circle"].get("max"),
                    "above_120": cell[a]["circle"].get("above_120"),
                    "missing": cell[a]["circle"]["missing"]} for a in ARMS}
    circ[sk]["square_range_A"] = cell["A_resamp_scaled"]["square"].get("range")
out["circles"] = circ

with open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-05-square-tail-factorial-posthoc.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
