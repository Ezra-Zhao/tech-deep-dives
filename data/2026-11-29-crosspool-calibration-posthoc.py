"""Cross-pool posthoc: compute CROSS-ref errors from pooled upper medians."""
import json, math, os
BASE="/home/hatch/workspace/your_files/顶刊技术文章/data"
d=json.load(open(os.path.join(BASE,"2026-11-29-crosspool-calibration-bench.json")))
pools=d["pools"]; scales=d["scales"]
refs={p:pools[p]["refs_new"] for p in pools}
old=d["refs_old"]
MAIN=[s for s in scales if 0.12<=s<=0.8]
COMMON=[s for s in MAIN if s!=0.5]
HEALTH=[0.65,0.5,0.4,0.35]
def sh(um,ref): return math.sqrt(um/ref) if um and ref else None
out={"refs":{p:{k:refs[p][k]["ref"] for k in refs[p]} for p in pools},"old":old,"pools":{}}
for p in pools:
    other="X2" if p=="X1" else "X1"
    pts={}
    for rec in pools[p]["pooled_points"]:
        s=rec["s"]; pts[str(s)]={}
        for key in ("m7","m3","raw"):
            um=rec[f"upper_med_{key}"]
            e={}
            for tag,ref in (("old",old[key]),("own",refs[p][key]["ref"]),("cross",refs[other][key]["ref"])):
                v=sh(um,ref); e[tag]=round(v/s-1,4) if v else None
            pts[str(s)][key]=e
        # MED3 per tag
        for tag,refmap in (("old",old),("own",{k:refs[p][k]["ref"] for k in old}),("cross",{k:refs[other][k]["ref"] for k in old})):
            vals=[]
            for key in ("m7","m3","raw"):
                v=sh(rec[f"upper_med_{key}"],refmap[key]); vals.append(v)
            med=sorted(vals)[1]; pts[str(s)][f"med3_{tag}"]=round(med/s-1,4)
    def stats(key,tag,ss):
        es=[pts[str(s)][key][tag] for s in ss if pts[str(s)][key][tag] is not None]
        return {"bias":round(sum(es)/len(es),4),"mae":round(sum(abs(x) for x in es)/len(es),4),"bad":sum(1 for x in es if abs(x)>0.10),"n":len(es)}
    summ={}
    for key in ("m7","m3","raw"):
        summ[key]={tag:{"main":stats(key,tag,MAIN),"common":stats(key,tag,COMMON),"health":stats(key,tag,HEALTH)} for tag in ("old","own","cross")}
        # replacement prediction: cross bias predicted from own errors shifted by sqrt(own_ref/cross_ref)
        ratio=math.sqrt(refs[p][key]["ref"]/refs[other][key]["ref"])
        pred=[]
        for s in COMMON:
            eo=pts[str(s)][key]["own"]
            if eo is not None: pred.append((1+eo)*ratio-1)
        pred_bias=round(sum(pred)/len(pred),4)
        actual=summ[key]["cross"]["common"]["bias"]
        summ[key]["replace_pred_common_bias"]=pred_bias
        summ[key]["replace_diff_pp"]=round(abs(actual-pred_bias)*100,2)
        # per-scale identity check max deviation
        devs=[]
        for s in scales:
            ec=pts[str(s)][key]["cross"]; eo=pts[str(s)][key]["own"]
            if ec is not None and eo is not None: devs.append(abs((1+ec)- (1+eo)*ratio))
        summ[key]["identity_max_dev"]=round(max(devs),4) if devs else None
    med={}
    for tag in ("old","own","cross"):
        es={str(s):pts[str(s)][f"med3_{tag}"] for s in scales}
        med[tag]={"bad_all":sum(1 for v in es.values() if abs(v)>0.10),
                  "mae_common":round(sum(abs(es[str(s)]) for s in COMMON)/len(COMMON),4),
                  "bias_common":round(sum(es[str(s)] for s in COMMON)/len(COMMON),4)}
    out["pools"][p]={"other":other,"points":pts,"summary":summ,"med3":med,
                     "truth":{"blooms":sum(s["actual_blooms"] for s in pools[p]["scenes"]),"buds":sum(s["actual_buds"] for s in pools[p]["scenes"])},"refs_new":refs[p]}
json.dump(out,open(os.path.join(BASE,"2026-11-29-crosspool-calibration-posthoc.json"),"w"),indent=1)
print(json.dumps({p:{"refs":out["pools"][p]["refs_new"],"summary":out["pools"][p]["summary"],"med3":out["pools"][p]["med3"]} for p in out["pools"]},indent=1))
