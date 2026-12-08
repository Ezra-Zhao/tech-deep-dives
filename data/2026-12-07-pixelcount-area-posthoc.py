import json, statistics as st
D="/home/hatch/workspace/your_files/顶刊技术文章/data/"
rows=json.load(open(D+"2026-12-07-pixelcount-area-bench.json"))["rows"]
def med(shape,arm,interp,s_list,field):
    v=[r[field] for r in rows if r["shape"]==shape and r["arm"]==arm and r["interp"]==interp and r["s"] in s_list and r[field] is not None]
    return round(st.median(v),2) if v else None
shapes=["circle6","square11","triangle17","pentagon10","hexagon7","diamond16","circle12","square21"]
nom={r["shape"]:r["nominal"] for r in rows}
out={}
for sh in shapes:
    e={}
    for arm,interp in [("full","LINEAR"),("none","NEAREST"),("none","LINEAR"),("full","NEAREST"),("close_only","NEAREST"),("open_only","NEAREST")]:
        # s=1 rows have interp NA; use LINEAR key mapping: for s=1 take interp NA rows
        def get(s_list,field):
            if s_list==[1.0]:
                v=[r[field] for r in rows if r["shape"]==sh and r["arm"]==arm and r["s"]==1.0 and r[field] is not None]
                return round(st.median(v),2) if v else None
            return med(sh,arm,interp,s_list,field)
        e[arm+"_"+interp]={
          "ca_s1":get([1.0],"norm_ca"),"px_s1":get([1.0],"norm_px"),
          "ca_hi":get([2.0,2.5,3.0],"norm_ca"),"px_hi":get([2.0,2.5,3.0],"norm_px")}
        a=e[arm+"_"+interp]
        a["d_ca"]=None if a["ca_s1"] is None or a["ca_hi"] is None else round(a["ca_hi"]-a["ca_s1"],2)
        a["d_px"]=None if a["px_s1"] is None or a["px_hi"] is None else round(a["px_hi"]-a["px_s1"],2)
    # per-s full LINEAR table
    e["full_LINEAR_pers"]={}
    for s in [1.0,1.5,2.0,2.5,3.0]:
        e["full_LINEAR_pers"][str(s)]={"ca":med(sh,"full","LINEAR" if s!=1.0 else "NA",[s],"norm_ca") if s!=1.0 else med(sh,"full","NA",[s],"norm_ca"),
                                      "px":med(sh,"full","LINEAR" if s!=1.0 else "NA",[s],"norm_px") if s!=1.0 else med(sh,"full","NA",[s],"norm_px")}
    out[sh]={"nominal":nom[sh],"arms":e}
json.dump(out,open(D+"2026-12-07-pixelcount-area-posthoc.json","w"),indent=1,ensure_ascii=False)
for sh in shapes:
    a=out[sh]["arms"]
    print(sh,"nom",nom[sh])
    for k,v in a.items():
        if isinstance(v,dict) and "ca_s1" in v: print(" ",k,v)
    print("  pers",a["full_LINEAR_pers"])
