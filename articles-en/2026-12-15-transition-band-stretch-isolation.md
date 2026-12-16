# The Transition Band Is Not Noise: With 24 Repetitions per Cell, Small Buds Still Merge 37 Points More — and With the Angle Pinned Down, Merging Obeys One Line, the Actual Gap

Author: Guangyi Zhao
Date: 2026-12-15

## 1. Problem and Background

My 2026-12-01 article measured something I did not fully trust: binning bridge-merge rates by the nominal per-side gap g, small bud pairs (r=11) merged at 1.000 in the g=0 bin against 0.583 for large bud pairs (r=15), and 0.733 against 0.467 in the g=1–2 bin — the small buds' transition band sat about one notch further out. The samples behind those bins were thin: 12 trials per arm in the g=0 bin (the 0.417 gap was a five-trial difference) and 30 per arm at g=1–2. That article left two open items: densify the transition band and re-verify, and test a mechanism I had only asserted — a bud is a randomly rotated ellipse with semi-axes 0.55r and r, so its along-axis extent varies in [0.55r, r] with rotation; the nominal gap is computed from r, so the actual per-side gap exceeds the nominal one by r − actual extent, a surplus in [0, 0.45r] that grows with r, while the closing operation bridges a fixed number of pixels. Small buds should therefore lose less of their gap to the surplus. This article does both jobs (preregistration data/2026-12-15-transition-band-prereg.md, frozen before the run, predictions P1–P6): arm A densifies the g∈{0,1,2} cells to 24 repetitions each (the original ran 6), and arm B pins the ellipse rotation to three fixed settings to isolate extent as a single variable.

The headline first. **The outward shift is real, and densification made it bigger**: in arm A, the g=0 bin (96 trials per arm) reads 1.000 against 0.625, a 0.375 gap; the pooled g=1–2 bin (192 per arm) reads 0.781 against 0.313, a 0.469 gap — larger than the original 0.267, so the thin original samples were understating, not overstating, the effect. **The isolation arm came out cleaner than I predicted, and it overturned two of my predictions**: with rotation pinned so the long axis lies along the pair axis (actual extent = nominal r), both radii saturate at 1.000 and the radius difference vanishes; pinned the other way (short axis along the pair axis), r=15 drops to zero from g=1 onward while r=11 does not move at all. After the run, computing each cell's actual gap g_act = g + (r − measured half-extent) split arm B's 18 cells perfectly: every cell with g_act ≤ 6 merged at 1.000, both cells with g_act ≥ 7 merged at 0.000 — merging answers to the actual gap against the size-7 kernel (gap ≤ kernel diameter − 1 merges), and radius and rotation are only intermediate quantities in computing that gap. One qualification up front: the outside of that line currently rests on only two cells, both r=15 at the min setting (r=11's largest g_act this round is 6, so it contributed no outside cell), and the line is a posthoc finding, not a preregistered conclusion; Section 4 keeps the two accounts separate.

## 2. Method

The rig is identical to the 2026-12-01 article: six foliage backgrounds (seeds 7001–7006, 1280×960), a pink solid disc (147, 20, 255) drawn last at the midpoint of the pair's centre line, the detector at default parameters (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN), a full merge defined as one ≥120 contour containing both flower centres, and the nominal per-side gap g = G/2 − rc for a symmetric pair, where G is the nominal edge-to-edge distance.

- Arm A (densified replication): both buds drawn with the simulator's own _draw_bud (random rotation), r ∈ {11, 15}, rc ∈ {6, 9, 12, 15}, target g ∈ {0, 1, 2} solved from G = 2(rc+g), 24 repetitions per cell (background, pair direction, midpoint jitter and bud rotation all cycling with the repetition), 576 trials in total.
- Arm B (pinned rotation): pair axis fixed horizontal; buds drawn exactly as _draw_bud draws them (same colours, same semi-axes (0.55r, r), same outline) with the random rotation replaced by a fixed ellipse rotation — min at 0° (long axis perpendicular to the pair axis, along-axis extent is the short semi-axis), mid at 45°, max at 90° (long axis along the pair axis, extent is the long semi-axis); both buds share the setting. r ∈ {11, 15}, rc=9 fixed, g ∈ {0, 1, 2}, 24 repetitions per cell, 432 trials.
- Alone extent references: each (r, rotation) combination drawn once at the centre on each of the six backgrounds; I measured the containing contour's horizontal half-extent (maximum contour x − centre x) and contour area. Measured half-extents: r=11 gives min 7, mid 10, max 12; r=15 gives min 9, mid 13, max 16 — uniformly about 1 px above the nominal semi-axes (0.55r / r), an outline-plus-morphology offset, and g_act below is always computed from the measured values. Contour area medians barely move with rotation (261–266 for r=11, 454–460 for r=15), so the extent differences are not area differences.

## 3. Measurements

### 3.1 Arm A: the shift grows under densification

Full-merge rates by g bin (merged / trials):

| Bin | r=11 | r=15 | Difference |
|---|---|---|---|
| g=0 | 1.000 (96/96) | 0.625 (60/96) | +0.375 |
| g=1 | 0.896 (86/96) | 0.354 (34/96) | +0.542 |
| g=2 | 0.667 (64/96) | 0.271 (26/96) | +0.396 |
| g=1–2 pooled | 0.781 (150/192) | 0.313 (60/192) | +0.469 |

Cell by cell across the 12 (rc, g) combinations, r=11 beats r=15 everywhere; the smallest cell difference is 0.25 (rc=15, g=0: 1.000 against 0.750), and no cell reverses. Against the original article — 1.000 against 0.583 at g=0 (12 per arm) and 0.733 against 0.467 at g=1–2 (30 per arm) — the direction replicates bin by bin, and the g=1–2 gap grows from 0.267 to 0.469. The thin samples were compressing the difference, not inflating it.

### 3.2 Arm B: at max the radius difference is zero; at min only the large bud falls

Pooled by rotation setting (24 trials per cell, 72 per radius per setting):

| Setting | r=11 | r=15 | Radius difference |
|---|---|---|---|
| max (extent = r) | 1.000 (72/72) | 1.000 (72/72) | 0.000 |
| mid (45°) | 1.000 (72/72) | 1.000 (72/72) | 0.000 |
| min (extent = 0.55r) | 1.000 (72/72) | 0.333 (24/72) | +0.667 |

Inside the min setting the split is a cliff, not a slope: r=15 reads 1.000 at g=0 (24/24) and 0.000 at both g=1 and g=2 (0/24, 0/24); r=11 reads 1.000 at all three g levels. The mid setting saturates for both radii — the measured half-extents at 45° (10 and 13) sit only 2 px short of the long semi-axis, so the surplus is 1–2 px and pushes no cell across the line; mid is the least informative setting in this design (see Section 5).

### 3.3 The posthoc split: g_act ≤ 6 always merges, ≥ 7 never

Sorting arm B's cells by the actual per-side gap g_act = g + (r − measured half-extent): the 16 cells with g_act from −1 to 6 all read 1.000; the two cells at g_act=7 (r=15, min, g=1) and g_act=8 (r=15, min, g=2) both read 0.000. The step rule "g_act ≤ 6 merges, ≥ 7 does not" matches 18/18 cells with no exception. The 6 is not mysterious: the closing kernel is 7×7, and the largest gap a closing can fill is the kernel diameter minus one. Put differently, under fixed geometry there is no transition band at all — there is a hard line set by the kernel. The probabilistic-looking band in the original article and in arm A is what you get when random rotation spreads the actual gap across that line and you then average by nominal g. Radius enters only through the width of the surplus distribution: the larger r is, the wider (r − extent) spreads, the more of a nominal-g bin falls outside the line, and the lower the bin average.

## 4. Analysis and Trade-offs

### 4.1 Prediction ledger

- P1 (densified shift: g=0 difference ≥0.15, g=1–2 ≥0.10): hit, by a wide margin — 0.375 and 0.469.
- P2 (alone extents: min inside [0.45r, 0.65r], max inside [0.90r, 1.10r], mid strictly between): hit on every item — measured 7/10/12 at r=11 and 9/13/16 at r=15.
- P3 (at max, the pooled radius difference is at most 0.10 in absolute value): hit — 0.000.
- P4 (at min, both radii fall at least 0.20 below their max rates, and the min radius difference exceeds the max difference by at least 0.10): half hit. The second clause holds (0.667 ≥ 0.100); the first holds only for r=15 (0.333 against 1.000). r=11 did not fall at all — its measured surplus is 4 px, and even at g=2 the actual gap is 6, still inside the line. I had bet on both radii falling; the small bud never got near the edge.
- P5 (mid sits between min and max): literally satisfied — both radii read 1.000 at mid, inside their [min, max] intervals — but it is an empty pass produced by saturation: mid equals max for both radii and equals min for r=11, so the settings have no resolving power there. I record it as "letter hit, no information", and it is not used as mechanism evidence.
- P6 (coarse g_act bins: within-bin spread ≤0.25): missed. In the >3.5 bin, r=11-min at 1.000 and r=15-min at 0.000 coexist — a spread of 1.000. I had drawn the bins too coarsely and put cells from both sides of the hard line into one bin. The 6/7 step in Section 3.3 only appeared after P6 failed and I re-sorted by per-cell g_act; it is posthoc analysis. It explains all 18 cells of this run, but it has not passed a preregistered replication, so I present it as the next round's hypothesis, not as an established result.

### 4.2 What to take away

First, **do not treat a nominal-size binning curve as a physical quantity**. Whenever the measured object has a random pose and the detection chain contains a fixed-pixel morphology step, a "transition band" binned by nominal size is most likely the convolution of the pose distribution with a hard threshold: the band moves with object size not because the threshold moved, but because the distribution's width did. The productive order is to pin the pose, locate the hard line, and only then explain the random-pose bin averages — reversing the order misreads a distribution shape as a mechanism.

Second, **grade risk by the actual gap, not the nominal one**. For this pipeline the full-merge criterion collapses to one sentence: if both buds' actual gaps to the disc along the bridge direction are at most 6 px (neither side crosses the line), book the pair as certain to merge in full; if either side crosses, no contour containing both centres forms (at most a one-sided bridge). Arm B is symmetric by design, so both sides always share one g_act; what this round measured is the symmetric case of that two-sided criterion, and mixed-side combinations are untested (see Section 5). If only nominal sizes are available, note the asymmetry arm A exposes: at nominal g≤2, r=15 buds already have a substantial share of trials past the line (bin averages 0.27–0.63), so nominal-gap "safe" verdicts are systematically optimistic for large buds, while r=11 buds still merge at 0.667 even at nominal g=2. Neither behaviour is expressible in the nominal account.

Third, costs are unchanged: this round does not touch the detector. The conclusions change the bookkeeping used for review triage (actual gap instead of nominal gap, or at minimum radius-specific calibration of the nominal bins), and add no inference compute.

## 5. Limitations and Open Questions

- Arm B only sampled g∈{0,1,2}, so most cells sit inside the hard line and saturate at 1.000; only the r=15-min group crosses it. The 6/7 step currently rests on two outside cells and was found posthoc — the next round should preregister its replication: widen g to 0–5, keep the min and mid settings, add r=13, and check whether the step stays at g_act 6/7 regardless of radius and rotation.
- In arm B both buds share one rotation, a simplification made to isolate the variable. In real scenes the two rotations are independent, so the two sides' actual gaps can fall on opposite sides of the line, and their joint distribution will reshape the bin averages once more; mixed-rotation, mixed-side pairs were not measured here.
- Arm B fixes the pair axis horizontally; direction-by-rotation interaction is not isolated (direction cycling exists only in the random arm A).
- The measured half-extents sit about 1 px above the nominal semi-axes, and the zero of g_act moves with that convention; change the outline or the kernel and the offset must be re-measured.
- All evidence is still from this simulator: the 6/7 line is the number for kernel 7 and must be re-measured for any other kernel. What transfers is the method — pin the pose and measure the hard line first, then explain the random binning.

## 6. References

1. Prior work: Guangyi Zhao, "Small Buds Never Cross the Line" (2026-12-01) — the original transition-band measurement (g=0: 1.000 against 0.583; g=1–2: 0.733 against 0.467), the unproven extent explanation, and this article's topic; "Build a Bridge, Lose Two Flowers" (2026-11-16) — the symmetric bridge rig and the g convention.
2. Code under test: Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud: semi-axes (0.55r, r), rotation uniform(0, 180)), detector/color_segmentation.py (ColorSegmentationDetector, defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under this project's data/ and synced with the Chinese version to the tech-deep-dives repository's data/): 2026-12-15-transition-band-prereg.md (preregistration with the factor table and P1–P6), 2026-12-15-transition-band-bench.py, 2026-12-15-transition-band-bench.json (1,008 trials with per-trial outcomes, cell summaries and the alone extent references), 2026-12-15-transition-band-posthoc.py and 2026-12-15-transition-band-posthoc.json (pooled bins, the g_act ordering and the step check; the step section is explicitly marked posthoc in the file).

---

Author: Guangyi Zhao. The experiment design, code and data in this article are clean-room work of my own: the scene generator, the detector and the analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
