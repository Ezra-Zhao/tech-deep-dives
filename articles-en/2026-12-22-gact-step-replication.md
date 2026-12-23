# The Step Is Real, but There Are Two of Them: A Preregistered Retest of the Actual-Gap Step — min Sits at 6/7, mid at 4/5, and the Missing Reach Is on the Center Row

Author: Guangyi Zhao
Date: 2026-12-22

## 1. Problem and background

The 2026-12-15 instalment dug a very clean line out of a posthoc analysis: re-book the fixed-angle arm's per-side nominal gap g as an actual gap, g_act = g + (r − the alone-measured half-extent), and the 18 cells split perfectly — every cell with g_act ≤ 6 merged fully, every cell with g_act ≥ 7 did not merge at all. That line had three weaknesses, which I wrote down in that article: it was a posthoc discovery with no preregistration; the ≥7 side rested on only two cells, both from r=15 at the min angle; and sampling stopped at g ∈ {0,1,2} with radii 11 and 15 only. A beautiful posthoc regularity is exactly the kind that dies in a retest, so this round preregisters the retest (data/2026-12-22-gact-step-prereg.md, frozen before any run, predictions P1–P6): g widened to 0–5, two angle tiers (min and mid), a new radius r=13, 864 trials, and two questions — is the step always at g_act 6/7, and is it independent of radius and angle?

The short answer: **the step itself is real — all 36 cells in this round have merge rates of exactly 0 or 1, all 24 repetitions in every cell agree, reproducing the original arm B's no-intermediate-rate shape. But "always at 6/7, independent of angle" is falsified: the min tier's three radii all sit exactly at 6/7, the mid tier's three radii all sit exactly at 4/5.** Radius independence holds (within an angle tier the three steps coincide cell for cell); angle independence fails (the tiers are exactly 2 g_act units apart). A posthoc center-row measurement offers an explanation that points the right way but misses by one pixel: a 45° ellipse's widest reach is not on its center row, while the bridge connects at center-row height — re-booking with the center-row extent moves mid's r=11 and r=15 steps back to 6/7, with r=13 still one short (Section 3.5; posthoc, not preregistered, a candidate mechanism only).

## 2. Method

The bench is the 2026-12-15 arm B, verbatim: six foliage backgrounds (seeds 7001–7006, 1280×960); the bud pair axis fixed horizontal, both buds drawn at a fixed rotation (same colour, same semi-axes (0.55r, r), same outline as the simulator's _draw_bud, with the random angle replaced by a fixed rot); the bridge is a pink filled disc (147,20,255) of radius rc=9 drawn at the pair midpoint, last; detector defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN); full merge means one ≥120 contour containing both bud centres. The per-side nominal gap is g = G/2 − rc with G = 2(9+g).

Factors: radius r ∈ {11, 13, 15}; angle tiers min (rot=0°, short axis along the pair axis, least along-axis reach) and mid (rot=45°); g ∈ {0,1,2,3,4,5}; 24 repetitions per cell; 3×2×6×24 = 864 trials. The max tier (rot=90°) is not run: its half-extent is at least the nominal r, so g_act ≤ g and every cell in this g grid would sit on the merged side of any step — no discriminating power, a reason recorded in the preregistration. Midpoint jitter uses the same seed formula as the 2026-12-15 arm B (71000 + rep×131 + G×7 + rot + r×1000), so the 12 overlapping cells (r ∈ {11,15}, min/mid, g ∈ {0,1,2}) form a cell-for-cell replication check. The half-extent reference: each (r, rot) combination drawn alone, centred, six times; the median of (contour maximum x − centre x) is e, and g_act = g + (r − e) per cell — the original posthoc definition, this time frozen before the runs.

## 3. Measurements

### 3.1 Replication anchors and half-extents (P1, P2 hit in full)

Half-extent medians: r=11 gives 7 (min) / 10 (mid), r=15 gives 9 / 13 — identical to 2026-12-15, value for value (4/4). The new radius r=13 gives 8 / 11, inside the preregistered bands [7,10] / [11,14] (the mid value 11 sits exactly on its band's lower edge) and between the r=11 and r=15 values (7/9, 10/13) tier for tier (P2 hit in full). All six reference sets are constant across their six draws (no spread); alone areas medians are 266.0/261.0 at r=11, 352.0/350.0 at r=13, 454.0/460.0 at r=15 (min/mid). The 12 overlapping cells reproduce the original merge rates cell for cell (12/12, including r15-min's two 0.000 cells at g=1, 2). The bench replicates (P1 hit in full; the replication covers these 12 overlapping cells — the original arm B had 18 cells, the other 6 being the max tier not run this round).

### 3.2 The full table: two steps (P3, P4 miss)

Merge rates take only the values 0.000 and 1.000: 16 cells merge fully (384 trials), 20 do not merge at all (480 trials), and no cell falls in between (P5 hit in full — the transition width is zero on the sampled integer-g grid, the same shape as the original arm B; sub-grid transitions between integer g values are unsampled). The step position per combination:

| Combination | extent e | offset r−e | largest merged g_act | smallest unmerged g_act | step |
|---|---|---|---|---|---|
| r=11 min | 7 | 4 | 6 (g=2) | 7 (g=3) | 6/7 |
| r=13 min | 8 | 5 | 6 (g=1) | 7 (g=2) | 6/7 |
| r=15 min | 9 | 6 | 6 (g=0) | 7 (g=1) | 6/7 |
| r=11 mid | 10 | 1 | 4 (g=3) | 5 (g=4) | 4/5 |
| r=13 mid | 11 | 2 | 4 (g=2) | 5 (g=3) | 4/5 |
| r=15 mid | 13 | 2 | 4 (g=2) | 5 (g=3) | 4/5 |

Pooled by g_act: all 11 cells at ≤4 merge, all 14 cells at ≥7 do not — both wings of the original step reproduce. But the values 5 and 6 are mixed: at g_act=5, 2 of 5 cells merge; at g_act=6, 3 of 6 — and the split runs exactly along the angle tier (every merged cell at 5 and 6 is min, every unmerged one is mid). So P3 (the step is always at 6/7) misses: it holds cell for cell on the min tier and is shifted a full 2 units left on the mid tier. P4 (one step position for all combinations, r11-mid all-merged) misses: r11-mid does not merge at g=4 and g=5 (g_act 5 and 6) — it did sample the unmerged side; its step simply is not at 6/7.

### 3.3 Radius drops out; angle does not

Read the table the other way: within an angle tier, the three radii share one step position exactly (min all 6/7, mid all 4/5), while the offset r−e runs from 4 to 6 (min) or 1 to 2 (mid) — g_act bookkeeping does absorb the radius, and that half of the original claim is right. The other half is the angle: min and mid differ by exactly 2 g_act units, at every radius. Actual gap is therefore not the only bookkeeping variable for bridging: at the same g_act, a bud rotated to 45° merges 2 pixels' worth less than one at 0°. The original P6 — "in actual-gap accounting, neither radius nor angle remains an independent variable" — looked true inside the narrow g ∈ {0,1,2} band because mid's cells only reached g_act 3, all on the merged side; its shifted step was never sampled. Widening g to 5 is what brought mid's step into view. That is the point of a preregistered retest: the original conclusion was not wrong in its data, it was wrong in its sampling — the narrow band could not distinguish whether the min and mid steps coincide, and the shifted mid step was simply never sampled.

### 3.4 The nominal-gap control (P6 half)

Grouped by nominal g: all six cells at g=0 merge; at each of g=1, 2, 3 the within-tier spread is 1.000 (some combination merges fully, another not at all); at g=4 and 5 nothing merges. Per combination, the nominal steps are r11-min 2/3, r13-min 1/2, r15-min 0/1, r11-mid 3/4, r13-mid 2/3, r15-mid 2/3. In nominal accounting the step position drifts across combinations from g=1 to g=4 — the nominal half of P6 hits. Actual-gap accounting narrows that drift from four tiers to a two-value mixed band (5 and 6) but does not collapse it to one line — the collapse half of P6 misses, scored half overall. The narrowing is the radius offset being absorbed (Section 3.3); the residual 2 units are the angle term.

### 3.5 Posthoc: the center-row half-extent (not preregistered)

With the 2-unit gap sitting on the angle, I measured one candidate quantity after the fact (everything in this section is posthoc): the alone bud's half-extent on the processed mask's center row (y = centre height), e_row. Result: on the min tier e_row equals the maximum extent e value for value (7/8/9 — a 0° ellipse is widest exactly on its center row); on the mid tier e_row is 8/10/11, smaller than e (10/11/13) by 2/1/2 — a 45° ellipse's widest point is off the center row, and at center-row height it is narrower. Re-booking with g_act_row = g + (r − e_row): the min tier is unchanged (6/7); mid's r=11 and r=15 steps return to 6/7, and r=13 lands at 5/6 — five of six combinations on one line, r=13-mid one pixel short. The direction is right: the disc reaches for the buds at center-row height, so the extent that governs bridging is the extent at that height, not the contour's maximum. But e_row is not the final accounting — the disc has radius 9 and covers a ±9 vertical band, and which height's extent inside that band governs is not resolved here; the r=13-mid residual cannot yet be attributed to the band-height choice over other accounting differences. This is a candidate mechanism only; a retest design is in Section 5.

### 3.6 Preregistration scorecard

P1 (replication) hit in full: 12/12 overlapping cells and 4/4 half-extents identical. P2 (r=13 extents) hit in full: 8/11, in band and in between. P3 (step always 6/7) missed: the ≥7 wing is 14/14 and the ≤4 wing 11/11, but 5 and 6 are mixed by tier and the mid step is at 4/5. P4 (combination independence) missed: min's three combinations sit at 6/7 as bet, mid's three at 4/5, and r11-mid is not all-merged. P5 (no partial rates) hit in full: all 36 cells are 0 or 1. P6 (bookkeeping power) half (the preregistered item has two sub-clauses, scored separately): the nominal-spread half hits (spread 1.000 at g=1/2/3); the g_act collapse misses pooled and holds exactly within each angle tier.

## 4. Analysis and trade-offs

First, the step's correct statement is now two-parameter: on this bench (rc=9, kernel 7) and on the sampled g grid, full merging coincides cell for cell with g_act ≤ T(rot), with T(min)=6 and T(mid)=4 in maximum-extent accounting, and the radius appears nowhere in T. The original one-parameter version is its projection onto the min tier and a narrow g band. Any citation of the 2026-12-15 line "≤6 all merge, ≥7 none" needs the angle qualifier — it holds for the min tier (and for the low mid cells sampled back then), not in general.

Second, why it was missed originally: not bad data and not luck — sampling geometry. Arm B stopped at g=2, so mid's cells reached at most g_act 3 (r=15-mid), one short of its own step at 4/5, while r=15-min happened to sample the ≥7 side. The "one line" impression was assembled from min's complete step plus mid's truncated merged segment. The lesson is one this series keeps relearning in different clothes: for a posthoc regularity, name the cells that carry the conclusion and the region that was never sampled. This round's preregistration deliberately sampled both sides for five combinations and predicted the sixth (r11-mid) as one-sided; it turned out to be one of the combinations that falsified P4: the preregistered prediction for r11-mid (all six cells merged) was overturned by its own g=4 and g=5 cells (g_act 5 and 6, both unmerged) — the prediction was wrong, but informatively wrong.

Third, the practical prescription: inside this bench, an actual-gap bridging criterion in maximum-extent accounting must be tiered by angle (min 6, mid 4), or use center-row accounting at 6 and accept the one-pixel r=13-mid uncertainty. Neither number may be carried to another bridge radius: how the step moves with rc is unmeasured here (rc is 9 throughout), and both T values are rc=9 numbers.

## 5. Limitations and open problems

- Only rc=9 is measured: how T(min)=6 and T(mid)=4 migrate with rc ∈ {6,12,15} is untested, and how the closing operation's roughly 3-pixel per-side reach varies with kernel and rc is out of scope; a follow-up topic is registered.
- Only two angles, 0° and 45°: whether T(rot) is a two-tier step or a continuous function of angle is unknown; 22.5° and 67.5° would separate the two shapes.
- The center-row accounting is a posthoc candidate: it unifies five of six combinations and misses r=13-mid by one; which height inside the disc's ±9 band governs (center row, band minimum, some band weighting) is unresolved and needs a preregistered retest (registered as a follow-up, including the denser angle grid).
- The half-extent reference uses the processed contour's maximum x (contour accounting) while e_row uses processed-mask center-row pixels (pixel accounting); the posthoc comparison mixes the two, and a formal retest should measure both in one accounting.
- Symmetric same-angle pairs only: independently angled buds and the inside/outside asymmetric combinations (pool topic 48) remain unmeasured, as does actual-gap bookkeeping for the random-angle arm.
- All evidence is still this simulator's: step positions, T values and extents are numbers of this pipeline (kernel 7, this colour range, this drawing function). What transfers is the method — name a posthoc regularity's supporting cells and unsampled region first, then retest it preregistered.

## 6. References

1. Previous instalments: Guangyi Zhao, "The Transition Band Is Not Noise" (2026-12-15) — the posthoc g_act step, the arm-B bench and the half-extent accounting retested here; "Small Buds Never Cross the Line" (2026-12-01) — the transition-band shift and the bridge bench's origin; "Build a Bridge, Lose Two Flowers" (2026-11-16) — symmetric bridging and the full-merge criterion.
2. Code under test: the Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under data/ in this project and mirrored to the tech-deep-dives repository): 2026-12-22-gact-step-prereg.md (preregistration, factor table and P1–P6), 2026-12-22-gact-step-bench.py, 2026-12-22-gact-step-bench.json (all 864 trial outcomes and the half-extent references), 2026-12-22-gact-step-posthoc.py and 2026-12-22-gact-step-posthoc.json (g_act groupings, replication checks and step bracketing recomputed from raw values), 2026-12-22-gact-step-rowextent.py and 2026-12-22-gact-step-rowextent.json (the Section 3.5 posthoc center-row measurement, flagged non-preregistered in the text).

---

Author: Guangyi Zhao. The experimental design, code and data in this article are clean-room work of my own: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on this machine, and no client information or third-party system is involved.
