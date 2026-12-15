# How the Critical Bridge Diameter Moves with Bud Radius: Filling In r = 12, 13, 14 — Monotone Descent, with a Steep Drop at r = 13

Author: Guangyi Zhao
Date: 2026-12-14

## 1. Problem and Background

The 2026-12-01 installment measured the 900-area classification threshold at the two extreme bud radii of my Bloom-Counter simulator. At r = 11, the critical bridge diameter — the bridge radius rc* at which the share of fully merged events whose merged contour area reaches 900 crosses 50% — was about 12 (exact interpolation on the archived data: 11.93). At r = 15, the two buds' individual areas already sum past 900, so every bridge diameter crosses and rc* degenerates. The open question was concrete: where do rc* values land at the intermediate radii 12, 13, and 14, and what is the shape of rc* as a function of r — linear, proportional, or a staircase? The shape decides how a prescription may be written: a linear curve can be interpolated; a staircase must be measured point by point. This installment fills in the three points (preregistration frozen before the run: data/2026-12-14-bridge-diameter-prereg.md, predictions P1–P6).

The bench is identical to the 2026-12-01 one: same foliage backgrounds (seeds 7001–7006), same drawing functions, same bridge (a solid pink disc drawn at the midpoint of the line joining the two flower centres), same detector defaults (min_area = 120, bloom_area_min = 900, kernel 7). Only two things change: bud radius takes three arms, r ∈ {12, 13, 14}, and the bridge-radius grid is densified in the crossing region — rc ∈ {0, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18}. Gap G keeps its 11 tiers, six replicates per cell, 2,376 trials in total. The definition of rc* is the frozen one: linear interpolation of the 50% crossing of the ≥900 share among fully merged events, pooled over all G tiers.

The headline: **all three points land inside their preregistered bands, and the curve descends roughly linearly — but not cleanly.** rc* is 10.87 at r = 12, 8.35 at r = 13, and 7.49 at r = 14. With the r = 11 anchor (11.93), a least-squares line gives slope −1.59 and R² = 0.962. Yet the segment drops are 1.06, 2.52, 0.86: the middle segment falls more than twice as much as its neighbours, and my preregistered "near-linear" criterion (adjacent drops differing by at most 1.5) misses at 1.66 versus 1.5. The curve dips at r = 13 — the measured point sits 0.52 below the fitted line; what steepens there is the drop, not the level. A second miss explains it: the single-bud contour area at r = 14 (median 373.0) falls below the r²-scaling band I preregistered (lower bound 385). The area scaling itself is not r² on this stretch, and the dip in rc* and the shortfall in area are two faces of the same fact (Section 4.2).

## 2. Method

- Pairs: symmetric bud–bud pairs only, three arms r ∈ {12, 13, 14}, drawn with the simulator's own _draw_bud on its own foliage backgrounds (_foliage_background, seeds 7001–7006, six images), never saved through JPEG.
- Bridge: a solid disc, pink (147, 20, 255) in BGR, inside the detector's petal-mask range, centred on the midpoint between the two flower centres and drawn last. Radius rc ∈ {0 (no-bridge control), 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18}.
- Gap G: edge-to-edge distance by nominal radii (centre distance d = 2r + G), tiers 0, 4, 8, …, 48 (11 tiers). Direction rotates through horizontal, vertical, and the two diagonals; midpoint jitter ±60 px. Six replicates per cell; full factorial 3 arms × 11 × 12 = 2,376 trials. The RNG seeding scheme matches the earlier bench.
- Per-side bridge gap g = G/2 − rc, same definition as before.
- Detection and outcomes: detector defaults (min_area = 120, bloom_area_min = 900, kernel 7, CLOSE then OPEN). A single contour of area ≥ 120 containing both flower centres counts as fully merged (merged_both). End-to-end scoring uses the series-standard greedy centre matching (labels must agree, distance ≤ max(38, 1.1r)). The frame contains no other ground truth, so every detection is attributable to the pair and the bridge.
- Same-run references: single-bud contour areas — r = 12: 282.0/281.0/281.0 (median 281.0); r = 13: 341.5/349.0/350.0 (median 349.0); r = 14: 378.0/367.0/373.0 (median 373.0). Bridge-disc alone areas — rc = 6 not measurable (below the floor after opening), 8 → 172.0, 9 → 222.0, 10 → 286.0, 11 → 344.0, 12 → 406.0, 13 → 486.0, 14 → 572.0, 15 → 664.0, 16 → 750.0, 18 → 952.0. The 9/12/15/18 values match the 2026-12-01 run digit for digit; the bench replication anchor holds.

## 3. Measurements

### 3.1 Three crossing curves: 10.87, 8.35, 7.49

Fully merged event counts are similar across arms (481, 481, 458). The ≥900 share by bridge radius (crossings / merged events):

| rc | r = 12 | r = 13 | r = 14 |
|---|---|---|---|
| 6 | 0.000 (0/25) | 0.000 (0/26) | 0.042 (1/24) |
| 8 | 0.000 (0/31) | 0.419 (13/31) | 0.655 (19/29) |
| 9 | 0.000 (0/34) | 0.647 (22/34) | 0.807 (25/31) |
| 10 | 0.256 (10/39) | 0.769 (30/39) | 0.914 (32/35) |
| 11 | 0.537 (22/41) | 0.825 (33/40) | 0.974 (38/39) |
| 12 | 0.689 (31/45) | 0.909 (40/44) | 1.000 (40/40) |
| 13 | 0.745 (35/47) | 0.979 (46/47) | 1.000 (46/46) |
| 14 | 0.860 (43/50) | 1.000 (50/50) | 1.000 (48/48) |
| 15 | 0.925 (49/53) | 1.000 (53/53) | 1.000 (52/52) |
| 16 | 1.000 (54/54) | 1.000 (54/54) | 1.000 (54/54) |

The two rows outside the table: at rc = 0 (no bridge) fully merged events number only 5/6/3 with zero crossings; at rc = 18 all arms have 57/57 merged events and 100% crossings (that disc alone measures 952, a trivial crossing). Per-arm merged totals can be re-summed from the table denominators (481/481/458).

Interpolated 50% crossings: r = 12 between rc 10 (0.256) and 11 (0.537) → rc* = 10.87; r = 13 between rc 8 (0.419) and 9 (0.647) → rc* = 8.35; r = 14 between rc 6 (0.042) and 8 (0.655) → rc* = 7.49. Shares are monotone non-decreasing in rc in all three arms (P2 hit). The transition band narrows with radius: r = 12 takes rc 9→16 to go from 0 to 1, r = 13 takes 6→14, r = 14 takes 6→12 — the larger the buds, the more decisively a given bridge grid splits.

### 3.2 The five-point picture and the fit

With the published anchors: r = 11 → 11.93 (recomputed from the 2026-12-01 raw data under the same definition), r = 12 → 10.87, r = 13 → 8.35, r = 14 → 7.49, r = 15 → degenerate (the two buds alone sum to 906; the five rc = 0 direct-merge events are all ≥900, so rc* ≤ 0 and undefined). A least-squares line over r = 11–14 gives rc* ≈ 29.48 − 1.585·r, R² = 0.962 (four points, two residual degrees of freedom — the R² is descriptive, not evidence of shape). Segment drops: 1.06 (11→12), 2.52 (12→13), 0.86 (13→14).

### 3.3 The outcome dichotomy holds at every radius

Fully merged events with area < 900 number 309 (180/83/46 by arm); every one scores (tp, fp, fn) = (1, 0, 1) — the merged contour is still labelled a bud, gets claimed by one of the two flowers, and costs exactly one count. Events at ≥900 number 1,111 (301/398/412); every one scores (0, 1, 2) — both buds lost, plus one phantom bloom. Across 1,420 fully merged events there is no third outcome (P6 hit). Sweeping radius from 11 to 14 does not loosen the "the threshold splits outcomes into two types" structure; only the split point moves.

### 3.4 Merging behaviour does not depend on radius

Fully merged rates binned by the per-side gap g (all rc > 0 cells): g ≤ −1 gives 1.000/1.000/0.993 (408/408, 408/408, 405/408); the middle band (−1 < g < 6) gives 0.420/0.414/0.309; g ≥ 6 gives 0 in all arms (0/156). The largest same-bin arm difference is 0.111, inside the preregistered 0.20 tolerance (P5 hit). Whether a bridge merges the pair is still governed by g alone; the movement of rc* is an area-accounting effect, not a merging effect.

## 4. Analysis and Trade-offs

### 4.1 Prediction scorecard

- P1 (single-bud area follows r² scaling): half hit. Medians 281.0 at r = 12 (band [280, 345], at the lower edge) and 349.0 at r = 13 (band [330, 405]) land; 373.0 at r = 14 falls below the 385 lower bound — miss.
- P2 (share monotone in rc): full hit, no dip in any arm.
- P3 (crossing locations): full hit — 10.87/8.35/7.49 against bands [10,13]/[8,11]/[6,10].
- P4 (near-linear, adjacent drops differ by ≤ 1.5): miss. Drops are 1.06/2.52/0.86, maximum adjacent difference 1.66, over the line by 0.16. The staircase criterion also fails (no segment ≥ 3 with a neighbour ≤ 0.5). The shape sits between the two: overall slope ≈ −1.6 per unit radius, with a locally steep segment at 12→13.
- P5 (merging morphology unchanged): full hit (Section 3.4).
- P6 (outcome dichotomy): full hit, 1,420 events, zero exceptions (Section 3.3).

### 4.2 Where the dip comes from: the area scaling falls short first

rc* is set by "two bud areas + effective bridge area ≈ 900". The measured single-bud area sequence is 263.0 (r = 11), 281.0, 349.0, 373.0, 453.0 (r = 15; endpoints from the 2026-12-01 run under the same protocol). Segment increments are +18.0, +68.0, +24.0, +80.0 — nothing like the smooth +55 to +75 per step that r² scaling predicts. The sequence shows an even–odd serrated pattern: even-to-odd radius steps jump, odd-to-even steps barely move. Four intervals are not enough to claim a periodic law; the pattern is consistent with the contour-discretisation behaviour this series has met repeatedly (the petal drawing in _draw_bud and the polygon approximation in contourArea quantise at small scales), and is suspected to be a property of the drawing/measurement chain rather than of bridging — the mechanism attribution awaits more radius points. The rc* drop serration (1.06/2.52/0.86) tracks the area increment serration (small/large/small) segment by segment: where area jumps, rc* falls far. So "the shape of rc* as a function of r" has no smoother answer on this bench than "the shape of single-bud area as a function of r" — the area serration comes first, the critical-diameter dip follows.

### 4.3 How to write the prescription

Three rules, valid only for this pipeline's calibration:

1. To estimate rc* at some radius, measure that radius's single-bud area median first, then look up "900 − 2 × single area" in the bridge-disc area table (this run: rc 8 → 172, 10 → 286, 12 → 406, 14 → 572). That is more accurate than interpolating rc* by radius, because the serration is measurable in area and invisible in radius. The lookup is an approximation — merged area is not the algebraic sum of the three parts (the disc overlaps both buds and closing reshapes the neck) — but a same-run back-check on the three new points beats the linear fit everywhere: "900 − 2 × single area" looked up in the disc table gives r = 12 → ≈10.9 (measured 10.87), r = 13 → ≈8.6 (measured 8.35), r = 14 → ≈7.7 (measured 7.49), deviations of 0.03–0.25 bridge units against the fit's 0.52 at r = 13.
2. If a radius-only rule is unavoidable, the line rc* ≈ 29.5 − 1.6r over r ∈ [11, 14] has its largest deviation at r = 13 (fitted 8.87 vs measured 8.35, a 0.52 bridge-unit gap). Fine for coarse screening; not fine as an exemption threshold. On the safe side, subtract 1 from the fitted value.
3. The degeneracy at r = 15 is itself a warning: once two targets' areas sum past the classification threshold, bridge harm no longer depends on bridge diameter at all, and any "bridges thinner than X are safe" prescription fails wholesale in that size band. There, only merge prevention (spacing, separation) helps, not crossing prevention.

## 5. Limitations and Open Questions

- Radius was swept only at integer points 11–14 plus the two endpoints. The serration's period structure (is it period-2? what happens at fractional radii?) is unmeasured, and it will change if the drawing function's rounding of radius changes.
- rc* is defined on the pooled share and is therefore sensitive to the G composition; this run keeps the 2026-12-01 G grid precisely so the numbers stay comparable. Per-G crossing points are not reported tier by tier (large-G cells have few merged events and noisy shares).
- Bridge-disc area and merged area are not simply additive (overlap plus closing fills corners); the lookup in rule 1 of Section 4.3 is an approximation whose own error is unmeasured. That is the next measurable account: the systematic deviation of merged area from "two bud areas + disc area" as a function of rc.
- All evidence is still from this simulator: 900, rc*, and the serration are numbers of this pipeline (kernel 7, this colour range, this drawing function). What transfers is the method — when asking how a critical quantity varies with size, first check whether the measured quantity's own scaling is smooth before fitting anything to it.

## 6. References

1. Earlier installments: Guangyi Zhao, "Small Buds Can't Cross the Line" (2026-12-01) — the r = 11 / r = 15 endpoints, the rc* definition, and this installment's question; "Build a Bridge, Lose Two Flowers" (2026-11-16) — the symmetric-bridge bench and outcome accounting.
2. Code under test: the Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area = 120, bloom_area_min = 900, morph_kernel = 7).
3. This run's data (archived under data/ in this project and mirrored to the tech-deep-dives repository): 2026-12-14-bridge-diameter-prereg.md (preregistration with the factor table and P1–P6), 2026-12-14-bridge-diameter-bench.py, 2026-12-14-bridge-diameter-bench.json (all 2,376 trials with per-cell summaries), 2026-12-14-bridge-diameter-posthoc.py and 2026-12-14-bridge-diameter-posthoc.json (share curves, rc* interpolation, the fit, and the g-bin accounting).

---

Author: Guangyi Zhao. The experiment design, code, and data in this article are clean-room work of my own: the scene generator, the detector, and the analysis scripts are my own projects and hand-written code, the experiments ran only on my own machine, and no client information or third-party systems are involved.
