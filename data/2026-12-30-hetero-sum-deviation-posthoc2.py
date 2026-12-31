"""Supplement: rank correlations + P3 share breakdowns by rc/pair/G."""
import json, statistics as st
D = json.load(open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-30-hetero-sum-deviation-bench.json"))
T = D["trials"]; M = [t for t in T if t["merged_both"]]; Mc = [t for t in M if t["d_c"] is not None]

def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0]*len(xs); i = 0
    while i < len(xs):
        j = i
        while j+1 < len(xs) and xs[order[j+1]] == xs[order[i]]: j += 1
        avg = (i+j)/2 + 1
        for k in range(i, j+1): r[order[k]] = avg
        i = j+1
    return r

def spearman(a, b):
    ra, rb = ranks(a), ranks(b); n = len(a)
    ma, mb = st.mean(ra), st.mean(rb)
    num = sum((x-ma)*(y-mb) for x, y in zip(ra, rb))
    den = (sum((x-ma)**2 for x in ra) * sum((y-mb)**2 for y in rb)) ** 0.5
    return num/den

out = {}
out["spearman_dc_dpx"] = spearman([t["d_c"] for t in Mc], [t["d_px"] for t in Mc])
out["dc_minus_dpx_median"] = st.median([t["d_c"]-t["d_px"] for t in Mc])
out["spearman_absdc_rc"] = spearman([abs(t["d_c"]) for t in Mc], [t["rc"] for t in Mc])
pos = [t for t in M if t["overlap"] > 0]
def share(sub): return (sum(1 for t in sub if t["ov_large"] > t["ov_small"])/len(sub), len(sub)) if sub else None
out["P3_share_by_rc"] = {str(rc): share([t for t in pos if t["rc"] == rc]) for rc in D["rcs"]}
out["P3_share_by_pair"] = {f"{p[0]}-{p[1]}": share([t for t in pos if (t["r_small"], t["r_large"]) == tuple(p)]) for p in D["pairs"]}
out["P3_share_by_G"] = {str(g): share([t for t in pos if t["G"] == g]) for g in (8, 16, 24)}
# deep-overlap subset: G=8 and rc>=14
deep = [t for t in pos if t["G"] == 8 and t["rc"] >= 14]
out["P3_share_deep_G8_rcge14"] = share(deep)
out["P3_diff_median_deep"] = st.median([t["ov_large"]-t["ov_small"] for t in deep]) if deep else None
# merged counts by pair fixed
out["merged_by_pair_fixed"] = {f"{p[0]}-{p[1]}": [sum(1 for t in T if (t["r_small"], t["r_large"]) == tuple(p) and t["merged_both"]), 126] for p in D["pairs"]}
with open("/home/hatch/workspace/github/tech-deep-dives/data/2026-12-30-hetero-sum-deviation-posthoc2.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
