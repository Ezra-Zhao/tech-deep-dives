import json, math
import numpy as np
d = json.load(open('data/2026-12-14-bridge-diameter-bench.json'))
out = {"alone": d["alone"], "bridge_alone": d["bridge_alone"], "arms": {}}
for arm in ("bb12","bb13","bb14"):
    agg = {}
    gbin = {}
    sub900, ge900 = {}, {}
    for k, c in d["cells"].items():
        p, gs, rcs = k.split("|")
        if p != arm: continue
        rc = int(rcs.split("=")[1])
        nm = sum(1 for t in c["trials"] if t["merged_area"] is not None)
        ng = sum(1 for t in c["trials"] if t["merged_area"] is not None and t["merged_area"] >= 900)
        a = agg.setdefault(rc, [0,0]); a[0]+=nm; a[1]+=ng
        for t in c["trials"]:
            if t["merged_area"] is None: continue
            key = (t["tp"], t["fp"], t["fn"])
            tgt = ge900 if t["merged_area"] >= 900 else sub900
            tgt[str(key)] = tgt.get(str(key), 0) + 1
            if rc > 0:
                g = (int(gs.split("=")[1]))/2 + int(p[2:]) - rc  # per-side gap approx: d/2 - rc - r, d=2r+G
                g = (2*int(p[2:]) + int(gs.split("=")[1]))/2 - rc - int(p[2:])
                b = "le-1" if g <= -1 else ("ge6" if g >= 6 else "mid")
                gb = gbin.setdefault(b, [0,0]); gb[1]+=1
                if t["merged_both"]: gb[0]+=1
    shares = {rc: (v[0], round(v[1]/v[0],4) if v[0] else None) for rc, v in sorted(agg.items())}
    # rc* linear interpolation on share curve (excluding rc=0 no-bridge)
    pts = [(rc, s[1]) for rc, s in shares.items() if rc > 0 and s[1] is not None]
    rcstar = None
    for (x0,y0),(x1,y1) in zip(pts, pts[1:]):
        if y0 < 0.5 <= y1:
            rcstar = x0 + (0.5-y0)*(x1-x0)/(y1-y0); break
    if pts and pts[0][1] >= 0.5: rcstar = pts[0][0]
    out["arms"][arm] = {"shares_by_rc": shares, "rc_star": round(rcstar,2) if rcstar else None,
                        "sub900_outcomes": sub900, "ge900_outcomes": ge900, "g_bins": gbin}
# anchors from 2026-12-01 published bench
d1 = json.load(open('data/2026-12-01-smallbud-bridge-bench.json'))
agg={}
for k,c in d1["cells"].items():
    p,gs,rcs = k.split("|")
    if p != "bb11": continue
    rc=int(rcs.split("=")[1]); nm=sum(1 for t in c["trials"] if t["merged_area"] is not None)
    ng=sum(1 for t in c["trials"] if t["merged_area"] is not None and t["merged_area"]>=900)
    a=agg.setdefault(rc,[0,0]); a[0]+=nm; a[1]+=ng
pts=[(rc, v[1]/v[0]) for rc,v in sorted(agg.items()) if rc>0]
rc11=None
for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
    if y0<0.5<=y1: rc11 = x0+(0.5-y0)*(x1-x0)/(y1-y0)
out["anchor_r11_rc_star"] = round(rc11,2)
xs = np.array([11,12,13,14]); ys = np.array([rc11, out["arms"]["bb12"]["rc_star"], out["arms"]["bb13"]["rc_star"], out["arms"]["bb14"]["rc_star"]])
A = np.vstack([xs, np.ones_like(xs)]).T
slope, intercept = np.linalg.lstsq(A, ys, rcond=None)[0]
pred = slope*xs+intercept; ss_res = float(((ys-pred)**2).sum()); ss_tot = float(((ys-ys.mean())**2).sum())
out["fit"] = {"slope": round(float(slope),3), "intercept": round(float(intercept),2), "R2": round(1-ss_res/ss_tot,4),
              "points": {int(x): round(float(y),2) for x,y in zip(xs,ys)},
              "drops": [round(float(ys[i]-ys[i+1]),2) for i in range(3)]}
json.dump(out, open('data/2026-12-14-bridge-diameter-posthoc.json','w'), indent=2, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
