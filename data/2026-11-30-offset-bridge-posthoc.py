import json, statistics as st
D="/home/hatch/workspace/github/tech-deep-dives/data/"
new=json.load(open(D+"2026-11-30-offset-bridge-bench.json"))
old=json.load(open(D+"2026-11-16-bridge-clutter-bench.json"))
cells=new["cells"]
def binof(g):
    if g<=-1: return "<=-1"
    if g==0: return "0"
    if g<=2: return "1-2"
    if g<=5: return "3-5"
    return ">=6"
# symmetric curve from old (BB,bb pooled by g)
from collections import defaultdict
sym=defaultdict(list)
for k,c in old["cells"].items():
    pt,G,rc=k.split("|"); G=int(G[2:]); rc=int(rc[3:])
    if rc==0: continue
    r=38 if pt=="BB" else 15 if pt=="bb" else None
    if r is None: continue
    d=r+G+r; g=round(d/2-rc-r,1)
    sym[binof(g)].append(c["merged_both_rate"])
sym={k:round(sum(v)/len(v),3) for k,v in sym.items()}
# new by g_far bin (offset cells only f>0, plus f=0)
newfar=defaultdict(list); newnear=defaultdict(list)
for k,c in cells.items():
    newfar[binof(c["g_far"])].append(c["merged_both_rate"])
    newnear[binof(c["g_near"])].append(c["merged_both_rate"])
agg=lambda d:{k:round(sum(v)/len(v),3) for k,v in sorted(d.items())}
# P2: same g_near groups spread
near_groups=defaultdict(list)
for k,c in cells.items(): near_groups[c["g_near"]].append((c["g_far"],c["merged_both_rate"]))
p2={str(g):{"n":len(v),"mb_range":[min(x[1] for x in v),max(x[1] for x in v)]} for g,v in near_groups.items() if len(v)>=3}
# P3 half merge
band=[c for c in cells.values() if c["g_near"]<=3<c["g_far"]]
low=[c for c in cells.values() if c["g_far"]<=3]
p3={"band_n":len(band),"band_mon_mean":round(sum(c["mo_near_rate"] for c in band)/max(1,len(band)),3),
    "low_n":len(low),"low_mon_mean":round(sum(c["mo_near_rate"] for c in low)/max(1,len(low)),3),
    "mof_max":max(c["mo_far_rate"] for c in cells.values()),"mof_mean":round(sum(c["mo_far_rate"] for c in cells.values())/len(cells),3)}
# P4 max G with mb>=0.5 per rc,f pooled pair types
p4={}
for rc in (9,12,15):
    for f in (0.0,0.25,0.5,0.75):
        gs=[G for G in (8,16,24,32) if sum(cells[f"{pt}|G={G}|rc={rc}|f={f}"]["merged_both_rate"] for pt in ("BB","bb"))/2>=0.5]
        delta=cells[f"BB|G=16|rc={rc}|f={f}"]["delta"]
        p4[f"rc{rc}|f{f}"]={"maxG":max(gs) if gs else None,"delta":delta}
# P5 half-merge harm: trials with mo_near and not merged_both
near_ok=far_ok=0; near_n=far_n=0; bb_near={}; BB_near={}
for k,c in cells.items():
    pt=k.split("|")[0]
    for t in c["trials"]:
        if t["mo_near"] and not t["merged_both"]:
            near_n+=1; far_n+=1
            if t["out_b"]=="correct": near_ok+=1
            if t["out_a"]=="correct": far_ok+=1
            tgt=bb_near if pt=="bb" else BB_near
            tgt[t["out_b"]]=tgt.get(t["out_b"],0)+1
p5={"events":near_n,"near_correct_rate":round(near_ok/max(1,near_n),3),"far_correct_rate":round(far_ok/max(1,far_n),3),"bb_near_outcomes":bb_near,"BB_near_outcomes":BB_near}
# P6 monotonicity
mono_mb=0; mono_intact_rise=0; tot=0
for pt in ("BB","bb"):
    for G in (8,16,24,32):
        for rc in (9,12,15):
            seq=[cells[f"{pt}|G={G}|rc={rc}|f={f}"] for f in (0.0,0.25,0.5,0.75)]
            tot+=1
            if all(seq[i]["merged_both_rate"]>=seq[i+1]["merged_both_rate"] for i in range(3)): mono_mb+=1
            if seq[-1]["intact_rate"]-seq[0]["intact_rate"]>=0.30: mono_intact_rise+=1
p6={"groups":tot,"mb_nonincreasing":mono_mb,"intact_rise_ge030":mono_intact_rise}
# f=0 replication vs old
rep=[]
for pt in ("BB","bb"):
    for G in (8,16,24,32):
        for rc in (9,12,15):
            o=old["cells"].get(f"{pt}|G={G}|rc={rc}")
            if o: rep.append({"cell":f"{pt}|G={G}|rc={rc}","new":cells[f"{pt}|G={G}|rc={rc}|f=0.0"]["merged_both_rate"],"old":o["merged_both_rate"]})
rep_diff=[r for r in rep if abs(r["new"]-r["old"])>0.34]
out={"sym_curve_1116":sym,"new_by_gfar":agg(newfar),"new_by_gnear":agg(newnear),
     "p2_near_groups":p2,"p3":p3,"p4":p4,"p5":p5,"p6":p6,
     "f0_replication":{"n":len(rep),"diff_gt034":rep_diff,"max_abs_diff":max(abs(r["new"]-r["old"]) for r in rep)},
     "alone":new["alone"]}
json.dump(out,open(D+"2026-11-30-offset-bridge-posthoc.json","w"),indent=2,ensure_ascii=False)
print(json.dumps(out,indent=1,ensure_ascii=False))
