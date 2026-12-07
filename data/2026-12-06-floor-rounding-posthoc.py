"""Posthoc accounting for 2026-12-06 floor-rounding bench."""
import json

D = json.load(open("2026-12-06-floor-rounding-bench.json"))
OLD = json.load(open("2026-12-04-deepdown-band-bench.json"))
NBUD = 76  # buds in 4 scenes: 18+20+16+22 = 76 (verified from ORIG counts below)

out = {"floors": D["floors"], "nominal": D["nominal"], "census": D["census"]}
rows = {}
for sk, entry in D["curve"].items():
    r = {}
    for mode, cell in entry.items():
        r[mode] = {
            "floor": cell["floor"],
            "clean_bud_recall": cell["clean"]["bud_recall"],
            "clean_recall": cell["clean"]["recall"],
            "clean_bloom_recall": cell["clean"]["bloom_recall"],
            "clut_precision": cell["cluttered"]["precision"],
            "clut_f1": cell["cluttered"]["f1"],
            "clut_bud_recall": cell["cluttered"]["bud_recall"],
            "clut_det_total": cell["cluttered"]["det_total"],
            "true_sub_leak": cell["cluttered"]["pass_true_subfloor"],
            "radius_sub_leak": cell["cluttered"]["pass_radius_subfloor"],
            "pass_by_radius": cell["cluttered"]["pass_by_radius"],
        }
    # diffs vs round arm, in counts where derivable
    base = r["round"]
    for mode in ("floor", "ceil"):
        c = r[mode]
        r[mode + "_vs_round"] = {
            "bud_gain_count": round((c["clean_bud_recall"] - base["clean_bud_recall"]) * NBUD),
            "true_sub_leak_diff": c["true_sub_leak"]["passed"] - base["true_sub_leak"]["passed"],
            "radius_sub_leak_diff": c["radius_sub_leak"]["passed"] - base["radius_sub_leak"]["passed"],
            "f1_diff": round(c["clut_f1"] - base["clut_f1"], 4),
            "precision_diff": round(c["clut_precision"] - base["clut_precision"], 4),
            "det_total_diff": c["clut_det_total"] - base["clut_det_total"],
            "identical_headline": all(c[k] == base[k] for k in
                ("clean_bud_recall", "clean_recall", "clut_precision", "clut_f1", "clut_det_total")),
        }
    rows[sk] = r
out["rows"] = rows

# P1 replication vs 2026-12-04 m=0
rep = {}
for sk in ("s=0.22", "s=0.18", "s=0.15", "s=0.12", "s=0.1"):
    old = OLD["curve"][sk]["m=0.0"]
    new = rows[sk]["round"]
    rep[sk] = {
        "bud_recall_old": old["clean"]["bud_recall"], "bud_recall_new": new["clean_bud_recall"],
        "leak_old": old["cluttered"]["pass_true_subfloor"]["passed"], "leak_new": new["true_sub_leak"]["passed"],
        "match": old["clean"]["bud_recall"] == new["clean_bud_recall"]
                 and old["cluttered"]["pass_true_subfloor"]["passed"] == new["true_sub_leak"]["passed"]
                 and old["clean"]["recall"] == new["clean_recall"],
    }
out["replication_vs_20261204"] = rep
json.dump(out, open("2026-12-06-floor-rounding-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
