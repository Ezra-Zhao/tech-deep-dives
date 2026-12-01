"""Offset bridge clutter bench (2026-11-30). Bridge disc offset along pair axis.
Design frozen in data/2026-11-30-offset-bridge-prereg.md.
Usage: python3 2026-11-30-offset-bridge-bench.py <repo> <out_json_abs>
"""
import json, math, sys, os
import numpy as np
import cv2
REPO = sys.argv[1] if len(sys.argv)>1 else "/home/hatch/workspace/github/Bloom-Counter"
OUT = sys.argv[2]; PROG = OUT + ".progress.jsonl"
sys.path.insert(0, REPO); os.chdir(REPO)
from simulator.generate import _foliage_background, _draw_bloom, _draw_bud
from detector.color_segmentation import ColorSegmentationDetector
W0,H0=1280,960; BASE_MIN,BASE_BLOOM,BASE_KERNEL=120,900,7
PINK=(147,20,255); R_BLOOM,R_BUD=38,15
PAIR_TYPES={"BB":("bloom","bloom"),"bb":("bud","bud")}
RADII={"bloom":R_BLOOM,"bud":R_BUD}
GS=[8,16,24,32]; RCS=[9,12,15]; FS=[0.0,0.25,0.50,0.75]
BG_SEEDS=[7001,7002,7003,7004,7005,7006]
ANGLES=[0.0, math.pi/2, math.pi/4, -math.pi/4, math.pi/6, -math.pi/3]
def log(o):
    with open(PROG,"a") as f: f.write(json.dumps(o,ensure_ascii=False)+"\n")
    print(json.dumps(o,ensure_ascii=False),flush=True)
def contours_of(image):
    hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
    m=ColorSegmentationDetector._petal_mask(hsv)
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(BASE_KERNEL,BASE_KERNEL))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,ker); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,ker)
    cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    return [(c,float(cv2.contourArea(c))) for c in cnts if float(cv2.contourArea(c))>=BASE_MIN]
def containing(cs,x,y):
    for c,a in cs:
        if cv2.pointPolygonTest(c,(float(x),float(y)),False)>=0: return (c,a)
    return None
def score_pair(dets,truths):
    used=set(); tp=0
    for d in dets:
        best,bd=None,1e9
        for i,o in enumerate(truths):
            if i in used or o["label"]!=d.label: continue
            dist=math.hypot(d.cx-o["cx"],d.cy-o["cy"])
            if dist<bd: bd,best=dist,i
        if best is not None and bd<=max(38.0,truths[best]["r"]*1.1): used.add(best); tp+=1
    return tp,len(dets)-tp,len(truths)-tp
def draw_flower(img,rng,label,cx,cy,r):
    _draw_bloom(img,rng,cx,cy,r) if label=="bloom" else _draw_bud(img,rng,cx,cy,r)
backgrounds=[]
for s in BG_SEEDS:
    rng=np.random.default_rng(s); backgrounds.append(_foliage_background(rng,W0,H0))
log({"stage":"backgrounds","n":len(backgrounds)})
det=ColorSegmentationDetector()
alone={}
for label,r in (("bloom",R_BLOOM),("bud",R_BUD)):
    areas=[]
    for bi,bg in enumerate(backgrounds[:3]):
        img=bg.copy(); rng=np.random.default_rng(9000+bi); draw_flower(img,rng,label,640,480,r)
        hit=containing(contours_of(img),640,480); areas.append(round(hit[1],1) if hit else None); del img
    alone[label]=areas
log({"stage":"alone","alone":alone})
R={"detector":"color-segmentation-v0.1","base_params":{"min_area":BASE_MIN,"bloom_area_min":BASE_BLOOM,"morph_kernel":BASE_KERNEL},
   "gaps":GS,"rcs":RCS,"fs":FS,"bg_seeds":BG_SEEDS,"prereg":"data/2026-11-30-offset-bridge-prereg.md","alone":alone,"cells":{}}
for ptype,(la,lb) in PAIR_TYPES.items():
    ra=rb=RADII[la]
    for G in GS:
        d=ra+G+rb
        for rc in RCS:
            for f in FS:
                delta=f*(d/2)
                trials=[]
                for rep in range(6):
                    bg=backgrounds[rep]; ang=ANGLES[rep]
                    rng=np.random.default_rng(31000+rep*131+G*7+rc+int(f*100)*3)
                    jx=int(rng.integers(-60,61)); jy=int(rng.integers(-60,61))
                    mx,my=640+jx,480+jy
                    ax=int(round(mx-(d/2)*math.cos(ang))); ay=int(round(my-(d/2)*math.sin(ang)))
                    bx=int(round(mx+(d/2)*math.cos(ang))); by=int(round(my+(d/2)*math.sin(ang)))
                    # bridge centre offset toward B
                    ox=int(round(mx+delta*math.cos(ang))); oy=int(round(my+delta*math.sin(ang)))
                    img=bg.copy(); draw_flower(img,rng,la,ax,ay,ra); draw_flower(img,rng,lb,bx,by,rb)
                    cv2.circle(img,(ox,oy),rc,PINK,-1)
                    cnts=contours_of(img)
                    ha=containing(cnts,ax,ay); hb=containing(cnts,bx,by); hm=containing(cnts,ox,oy)
                    merged_both=bool(ha and hb and ha[0] is hb[0])
                    mo_near=False; mo_far=False
                    if hm and not merged_both:
                        if hb and hb[0] is hm[0]: mo_near=True
                        if ha and ha[0] is hm[0]: mo_far=True
                    def outcome(hit,label):
                        if hit is None: return "lost"
                        lab="bloom" if hit[1]>=BASE_BLOOM else "bud"
                        return "correct" if lab==label else "migrated"
                    truths=[{"label":la,"cx":ax,"cy":ay,"r":ra},{"label":lb,"cx":bx,"cy":by,"r":rb}]
                    tp,fp,fn=score_pair(det.detect(img),truths)
                    trials.append({"rep":rep,"merged_both":merged_both,"mo_near":mo_near,"mo_far":mo_far,
                        "out_a":outcome(ha,la),"out_b":outcome(hb,lb),
                        "area_a":round(ha[1],1) if ha else None,"area_b":round(hb[1],1) if hb else None,
                        "merged_area":round(ha[1],1) if merged_both else None,"tp":tp,"fp":fp,"fn":fn})
                    del img
                n=len(trials)
                cell={"n":n,"delta":round(delta,1),
                    "g_near":round(d/2-delta-rc-ra,1),"g_far":round(d/2+delta-rc-ra,1),
                    "merged_both_rate":round(sum(t["merged_both"] for t in trials)/n,4),
                    "mo_near_rate":round(sum(t["mo_near"] for t in trials)/n,4),
                    "mo_far_rate":round(sum(t["mo_far"] for t in trials)/n,4),
                    "intact_rate":round(sum(1 for t in trials if t["out_a"]=="correct" and t["out_b"]=="correct" and not t["merged_both"])/n,4),
                    "tp_hist":{str(k):sum(1 for t in trials if t["tp"]==k) for k in (0,1,2)},
                    "fp_mean":round(sum(t["fp"] for t in trials)/n,4),"fn_mean":round(sum(t["fn"] for t in trials)/n,4),
                    "trials":trials}
                R["cells"][f"{ptype}|G={G}|rc={rc}|f={f}"]=cell
                log({"stage":"cell","pair":ptype,"G":G,"rc":rc,"f":f,"mb":cell["merged_both_rate"],"mon":cell["mo_near_rate"],"mof":cell["mo_far_rate"]})
with open(OUT,"w") as fh: json.dump(R,fh,indent=2,ensure_ascii=False)
log({"stage":"DONE","out":OUT})
