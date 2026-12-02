"""Posthoc summary for 2026-12-01 small-bud bridge bench. Reads bench JSON only."""
import json, statistics as st
D = json.load(open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-01-smallbud-bridge-bench.json"))
out = {}
out["alone"] = D["alone"]; out["bridge_alone"] = D["bridge_alone"]
def med(v): return round(float(st.median(v)),1) if v else None
for arm in ("bud11","bud15"):
    vals=[a for a in D["alone"]["bud11" if arm=="bud11" else "bud15"] if a]
    out[f"alone_{arm}_median"]=med(vals); out[f"alone_{arm}_vals"]=vals
for rc,vals in D["bridge_alone"].items():
    out[f"bridge_alone_{rc}_median"]=med([a for a in vals if a])

cells=D["cells"]
def arm_cells(arm): return {k:v for k,v in cells.items() if k.startswith(arm+"|")}
for arm in ("bb11","bb15"):
    ac=arm_cells(arm)
    # merged events pooled
    ev=[]; ev_rc={}
    for k,c in ac.items():
        rc=int(k.split("rc=")[1])
        for t in c["trials"]:
            if t["merged_both"]:
                ev.append((rc,t)); ev_rc.setdefault(rc,[]).append(t)
    out[f"{arm}_merged_events"]=len(ev)
    out[f"{arm}_ge900_all"]=round(sum(1 for _,t in ev if t["merged_area"]>=900)/len(ev),4) if ev else None
    out[f"{arm}_ge900_by_rc"]={str(rc): (len(v), round(sum(1 for t in v if t["merged_area"]>=900)/len(v),4), med([t["merged_area"] for t in v]), min(t["merged_area"] for t in v), max(t["merged_area"] for t in v)) for rc,v in sorted(ev_rc.items())}
    # outcome by ge900
    for cond,name in ((lambda t: t["merged_area"]<900,"lt900"),(lambda t: t["merged_area"]>=900,"ge900")):
        sel=[t for _,t in ev if cond(t)]
        hist={}
        for t in sel: hist[(t["tp"],t["fp"],t["fn"])]=hist.get((t["tp"],t["fp"],t["fn"]),0)+1
        out[f"{arm}_outcome_{name}"]={"n":len(sel),"hist":{str(k):v for k,v in hist.items()}}
    # g-binned merged_both
    bins={"<=-1":[],"0":[],"1-2":[],"3-5":[],">=6":[]}
    for k,c in ac.items():
        rc=int(k.split("rc=")[1])
        if rc==0: continue
        g=c["g_a"]
        key="<=-1" if g<=-1 else "0" if g==0 else "1-2" if g<=2 else "3-5" if g<=5 else ">=6"
        for t in c["trials"]: bins[key].append(1 if t["merged_both"] else 0)
    out[f"{arm}_g_bins"]={k:(len(v), round(sum(v)/len(v),4) if v else None) for k,v in bins.items()}
    # rc=0 control
    ctrl={int(k.split("G=")[1].split("|")[0]): c for k,c in ac.items() if k.endswith("rc=0")}
    out[f"{arm}_rc0"]={str(g): (c["merged_both_rate"], c["intact_rate"]) for g,c in sorted(ctrl.items())}
    # max G with merged_both>=0.5 per rc
    mx={}
    for k,c in ac.items():
        rc=int(k.split("rc=")[1]); G=int(k.split("G=")[1].split("|")[0])
        if c["merged_both_rate"]>=0.5: mx[rc]=max(mx.get(rc,-1),G)
    out[f"{arm}_maxG_ge50"]=mx
    # merged_one overall in non-merged cells
    mo=[c["merged_one_rate"] for c in ac.values()]
    out[f"{arm}_merged_one_mean"]=round(sum(mo)/len(mo),4)
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open("/home/hatch/workspace/your_files/顶刊技术文章/data/2026-12-01-smallbud-bridge-posthoc.json","w"), indent=1, ensure_ascii=False)
