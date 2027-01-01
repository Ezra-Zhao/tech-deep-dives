"""Work-area G distribution (2026-12-31), geometry-only replication of
simulator/generate.py _place for bud-bud pairs. Method frozen in
data/2026-12-31-zero-line-plane-prereg.md. No rendering.
Usage: python3 2026-12-31-g-distribution.py <repo> <out_json>
"""
import json, math, sys
import numpy as np

sys.path.insert(0, sys.argv[1])
from simulator.generate import _place

W, H = 1280, 960
N_SCENES = 400
pairs_G, nn_G = [], []
for i in range(N_SCENES):
    seed = 20261231 + i
    rng = np.random.default_rng(seed)
    n_buds = 15 + (i % 12)  # deterministic rotation 15..26
    # consume rng in generate_image order: foliage (unknown draws) is skipped;
    # placement geometry only depends on radii + _place draws, documented in prereg posthoc note.
    bud_radii = [int(v) for v in rng.integers(11, 17, size=n_buds)]
    centers = _place(rng, W, H, bud_radii)
    pts = [(c, r) for c, r in zip(centers, bud_radii)]
    for a in range(len(pts)):
        best = None
        for b in range(len(pts)):
            if a == b:
                continue
            (xa, ya), ra = pts[a]; (xb, yb), rb = pts[b]
            g = math.hypot(xa - xb, ya - yb) - ra - rb
            if best is None or g < best:
                best = g
            if a < b:
                pairs_G.append(g)
        if best is not None:
            nn_G.append(best)

pairs_G = np.array(pairs_G); nn_G = np.array(nn_G)
grid = [8, 12, 16, 20, 24, 28, 32, 36, 40]
def wbin(g):
    # nearest grid centre, bins width 4, band [8,44]
    if g < 8 or g >= 44:
        return None
    return min(grid, key=lambda c: abs(g - c))
from collections import Counter
cnt = Counter(wbin(g) for g in pairs_G if wbin(g) is not None)
tot = sum(cnt.values())
weights = {str(g): cnt[g] / tot for g in grid}
out = {
    "n_scenes": N_SCENES, "n_pairs": int(len(pairs_G)), "n_buds": int(len(nn_G)),
    "pairs_G_le44_share": float((pairs_G < 44).mean()),
    "pairs_G_in_band_8_44_share": float(((pairs_G >= 8) & (pairs_G < 44)).mean()),
    "nn_G_le44_share": float((nn_G < 44).mean()),
    "nn_G_median": float(np.median(nn_G)), "nn_G_p10": float(np.percentile(nn_G, 10)),
    "pairs_G_median": float(np.median(pairs_G)),
    "weights_band_conditional": weights,
    "band_pair_count": int(tot),
}
with open(sys.argv[2], "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(json.dumps(out, indent=2, ensure_ascii=False))
