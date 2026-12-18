"""Posthoc summary for 2026-12-17 deepdown kernel/route bench. Reads bench JSON only."""
import json

B = json.load(open("2026-12-17-deepdown-kernel-bench.json"))
out = {}
PRIOR_P = {0.15: 0.2763, 0.12: 0.1184, 0.10: 0.0132}
for sk, entry in B["results"].items():
    s = float(sk.split("=")[1])
    arms = entry["arms"]
    row = {}
    for name, a in arms.items():
        att = a["attribution"]
        lost = att["total"] - att["survives"]
        det_buds = round(a["clean"]["bud_recall"] * att["total"])
        row[name] = {
            "bud_recall": a["clean"]["bud_recall"], "bloom_recall": a["clean"]["bloom_recall"],
            "f1": a["clean"]["f1"], "precision": a["clean"]["precision"],
            "det_buds": det_buds, "att_survives": att["survives"],
            "tolerance_gap": det_buds - att["survives"],
            "attribution": att, "lost_total": lost,
            "morph_share_of_lost": round(att["morph_loss"] / lost, 4) if lost else None,
            "seg_share_of_lost": round(att["seg_loss"] / lost, 4) if lost else None,
            "clut_passed": a["cluttered"]["clutter_passed"],
            "clut_true_subfloor": a["cluttered"]["pass_true_subfloor"],
            "clut_precision": a["cluttered"]["precision"],
            "median_s": a["detect_median_s"],
        }
    row["P_replication_match"] = arms["P"]["clean"]["bud_recall"] == PRIOR_P[s]
    row["gain_K1_minus_P"] = round(arms["K1"]["clean"]["bud_recall"] - arms["P"]["clean"]["bud_recall"], 4)
    row["gain_U_minus_P"] = round(arms["U"]["clean"]["bud_recall"] - arms["P"]["clean"]["bud_recall"], 4)
    row["gain_U_minus_K1"] = round(arms["U"]["clean"]["bud_recall"] - arms["K1"]["clean"]["bud_recall"], 4)
    row["time_ratio_U_over_P"] = round(arms["U"]["detect_median_s"] / arms["P"]["detect_median_s"], 2)
    row["time_ratio_K1_over_P"] = round(arms["K1"]["detect_median_s"] / arms["P"]["detect_median_s"], 2)
    out[sk] = row

verdict = {}
for sk, row in out.items():
    s = float(sk.split("=")[1])
    need = 0.20 if s == 0.10 else 0.30
    verdict[sk] = {"U_ge_K1_all": row["gain_U_minus_K1"] >= 0,
                   "U_gain_over_P": row["gain_U_minus_P"], "needed": need,
                   "route_layer_holds": row["gain_U_minus_K1"] >= 0 and row["gain_U_minus_P"] >= need}
out["P7_verdict"] = verdict
out["checks"] = {
    "P1_all_match": all(out[f"s={s}"]["P_replication_match"] for s in (0.15, 0.12, 0.10)),
    "P4_K1_morph_zero_all": all(out[f"s={s}"]["K1"]["attribution"]["morph_loss"] == 0 for s in (0.15, 0.12, 0.10)),
}
json.dump(out, open("2026-12-17-deepdown-kernel-posthoc.json", "w"), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
