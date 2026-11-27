"""Posthoc summary for 2026-11-26 full recalibration bench. Analysis bands frozen in prereg."""
import json, statistics as st
BASE = "/home/hatch/workspace/your_files/顶刊技术文章/data"
d = json.load(open(f"{BASE}/2026-11-26-full-recalibration-bench.json"))
HEALTH = [0.8, 0.65, 0.4, 0.35]
FAIL = [0.30, 0.28, 0.25, 0.22]
LOW = [0.18, 0.15, 0.12, 0.10, 0.07]
def band_pts(pts, band): return [p for p in pts if p["s"] in band]
def mean(xs): return round(st.mean(xs), 4) if xs else None
out = {"refs_old": d["refs_old"], "pools": {}}
for name, pool in d["pools"].items():
    pts = pool["pooled_points"]
    rec = {"refs_new": {k: v["ref"] for k, v in pool["refs_new"].items()},
           "actual_total": sum(s["actual_blooms"] + s["actual_buds"] for s in pool["scenes"]), "estimators": {}}
    for key in ("m7", "m3", "raw"):
        e = {}
        for tag in ("old", "new"):
            h = band_pts(pts, HEALTH); f = band_pts(pts, FAIL); l = band_pts(pts, LOW)
            e[f"health_bias_{tag}"] = mean([p[f"err_{tag}_{key}"] for p in h if p[f"err_{tag}_{key}"] is not None])
            e[f"health_mae_{tag}"] = mean([abs(p[f"err_{tag}_{key}"]) for p in h if p[f"err_{tag}_{key}"] is not None])
            e[f"fail_bad_{tag}"] = sum(1 for p in f if p[f"err_{tag}_{key}"] is not None and abs(p[f"err_{tag}_{key}"]) > 0.10)
            e[f"fail_errs_{tag}"] = [p[f"err_{tag}_{key}"] for p in f]
            e[f"low_bad_{tag}"] = sum(1 for p in l if p[f"err_{tag}_{key}"] is not None and abs(p[f"err_{tag}_{key}"]) > 0.10)
            e[f"err_at_1_{tag}"] = [p[f"err_{tag}_{key}"] for p in pts if p["s"] == 1.0][0]
        if e["health_bias_old"]:
            e["health_recovery"] = round(1 - abs(e["health_bias_new"]) / abs(e["health_bias_old"]), 4)
        rec["estimators"][key] = e
    # MED3
    m = {}
    for tag in ("old", "new"):
        h = band_pts(pts, HEALTH)
        m[f"health_mae_{tag}"] = mean([abs(p[f"err_med3_{tag}"]) for p in h if p[f"err_med3_{tag}"] is not None])
        m[f"bad_all_{tag}"] = sum(1 for p in pts if p[f"err_med3_{tag}"] is not None and abs(p[f"err_med3_{tag}"]) > 0.10)
        m[f"health_bad_{tag}"] = sum(1 for p in h if p[f"err_med3_{tag}"] is not None and abs(p[f"err_med3_{tag}"]) > 0.10)
        m[f"identity_{tag}"] = [p[f"med3_identity_{tag}"] for p in pts]
    rec["med3"] = m
    # divergence shift in main band (health+fail)
    mb = band_pts(pts, HEALTH + FAIL)
    diffs = [round(p["div_new"] - p["div_old"], 4) for p in mb if p["div_new"] is not None and p["div_old"] is not None]
    rec["div_shift_main"] = {"diffs": diffs, "range": round(max(diffs) - min(diffs), 4) if diffs else None,
                             "div_old": [p["div_old"] for p in mb], "div_new": [p["div_new"] for p in mb]}
    rec["points"] = pts
    out["pools"][name] = rec
json.dump(out, open(f"{BASE}/2026-11-26-full-recalibration-posthoc.json", "w"), indent=2, ensure_ascii=False)
for name, rec in out["pools"].items():
    print(name, "refs_new", rec["refs_new"], "total", rec["actual_total"])
    for k, e in rec["estimators"].items():
        print(" ", k, "bias old/new", e["health_bias_old"], e["health_bias_new"], "rec", e.get("health_recovery"),
              "mae", e["health_mae_old"], e["health_mae_new"], "failBAD", e["fail_bad_old"], e["fail_bad_new"],
              "err@1", e["err_at_1_old"], e["err_at_1_new"])
    print("  med3 mae", rec["med3"]["health_mae_old"], rec["med3"]["health_mae_new"], "bad_all", rec["med3"]["bad_all_old"], rec["med3"]["bad_all_new"])
    print("  div shift range", rec["div_shift_main"]["range"], rec["div_shift_main"]["diffs"])
