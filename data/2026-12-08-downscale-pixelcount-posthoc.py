import json, statistics as st
D="/home/hatch/workspace/github/tech-deep-dives/data/"
R=json.load(open(D+"2026-12-08-downscale-pixelcount-bench.json"))
rows=R["partA"]; shapes=["circle6","square11","triangle17","pentagon10","hexagon7","diamond16","circle12","square21"]
nom={r["shape"]:r["nominal"] for r in rows}
def med(shape,arm,s_list,field):
    v=[r[field] for r in rows if r["shape"]==shape and r["arm"]==arm and r["s"] in s_list and r[field] is not None]
    return round(st.median(v),2) if v else None
out={"partA":{},"partB":{}}
for sh in shapes:
    e={}
    for arm in ("none","full"):
        a={"ca_s1":med(sh,arm,[1.0],"norm_ca"),"px_s1":med(sh,arm,[1.0],"norm_px")}
        for s in [0.8,0.65,0.5,0.4,0.3,0.22,0.15]:
            a[f"ca_{s}"]=med(sh,arm,[s],"norm_ca"); a[f"px_{s}"]=med(sh,arm,[s],"norm_px")
        mid=[0.5,0.4,0.3]
        a["ca_mid"]=med(sh,arm,mid,"norm_ca"); a["px_mid"]=med(sh,arm,mid,"norm_px")
        a["d_ca_mid_pct"]=None if a["ca_s1"] is None or a["ca_mid"] is None else round((a["ca_mid"]/a["ca_s1"]-1)*100,2)
        a["d_px_mid_pct"]=None if a["px_s1"] is None or a["px_mid"] is None else round((a["px_mid"]/a["px_s1"]-1)*100,2)
        a["bias_ca_s1_pct"]=round((a["ca_s1"]/nom[sh]-1)*100,2) if a["ca_s1"] is not None else None
        a["bias_px_s1_pct"]=round((a["px_s1"]/nom[sh]-1)*100,2) if a["px_s1"] is not None else None
        e[arm]=a
    out["partA"][sh]={"nominal":nom[sh],"arms":e}
for skey,entry in R["partB"].items():
    o={}
    for k,v in entry.items():
        o[k]={"floor":v["floor"],"clean":{kk:v["clean"][kk] for kk in ("precision","recall","f1","bud_recall","bloom_recall","det_total")},
              "cluttered":{kk:v["cluttered"][kk] for kk in ("precision","recall","f1","bud_recall","bloom_recall","det_total")},
              "leak_true_sub":v["cluttered"]["pass_true_subfloor"],"leak_radius_sub":v["cluttered"]["pass_radius_subfloor"]}
    out["partB"][skey]=o
json.dump(out,open(D+"2026-12-08-downscale-pixelcount-posthoc.json","w"),indent=1,ensure_ascii=False)
for sh in shapes:
    print(sh,"nom",nom[sh])
    for arm in ("none","full"):
        a=out["partA"][sh]["arms"][arm]
        print(" ",arm,"s1 ca/px",a["ca_s1"],a["px_s1"],"bias%",a["bias_ca_s1_pct"],a["bias_px_s1_pct"],"mid ca/px",a["ca_mid"],a["px_mid"],"d%",a["d_ca_mid_pct"],a["d_px_mid_pct"])
        print("   pers ca",[a[f"ca_{s}"] for s in [0.8,0.65,0.5,0.4,0.3,0.22,0.15]],"px",[a[f"px_{s}"] for s in [0.8,0.65,0.5,0.4,0.3,0.22,0.15]])
for skey,o in out["partB"].items():
    print(skey)
    for k,v in o.items(): print(" ",k,"floor",v["floor"],"clean bud/bloom/F1",v["clean"]["bud_recall"],v["clean"]["bloom_recall"],v["clean"]["f1"],"clut prec/F1/leak",v["cluttered"]["precision"],v["cluttered"]["f1"],v["leak_true_sub"])
