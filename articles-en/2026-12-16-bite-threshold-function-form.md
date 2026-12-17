# The Bite Threshold Is a Straight Line: With Five Radii at Step 1, bite* Grows Linearly with Radius, Slope 2.22

Author: Guangyi Zhao
Date: 2026-12-16

## 1. Problem and Background

My 2026-12-03 article left the cleanest open problem in this series. When a leaf-coloured disc occludes a single bud, the bite depth that decides extinction — bite* = r+rc−dc*, where dc* is the largest centre distance at which the loss rate is still 100% — measured 14 at r=11 and 21 at r=15: the threshold itself moves with host radius, which kills the constant model. But two points cannot fix a functional form: it could be proportional to diameter (the two ratios, 0.64 and 0.70, looked close), linear, or driven by the solo-area floor ratio. That article also carried a resolution debt: dc was sampled at step 3, so its tidy "+3 everywhere" could be hiding 1–2 px differences.

This article does both jobs (preregistration data/2026-12-16-bite-threshold-prereg.md, frozen before the run, with the discrimination order P3 and predictions P1–P6): radii extended to five — r=13 as the midpoint, r=9 and r=18 outside the simulator's bud interval of 11–16 and labelled as extrapolation points — and dc densified to step 1 around each curve's expected extinction line, step 3 outside the window. 461 cells, 2,766 trials.

The headline. **The five bite* values are 7, 12, 16, 21, 27 (r = 9, 11, 13, 15, 18); a least-squares line against radius gives slope 2.22 and intercept −12.7, with a maximum residual of 0.40 px** — at step-1 resolution, that is a straight line. The proportional model is clearly rejected: bite* as a fraction of diameter climbs monotonically from 0.39 at r=9 to 0.75 at r=18, a range of 0.36 against a preregistered tolerance of 0.08. And one old account needs correcting on the spot: step 1 reveals that r=11's dc* is rc−1, not the rc−3 reported on 2026-12-03 — the step-3 grid simply skipped two fully-extinct cells at dc=10 and 11, so the old bite*(r=11)=14 becomes 12; r=15's old values replicate exactly (dc*=rc−6, bite*=21). Putting the corrected 12 into the five-point fit with the three new points, the largest residual is 0.40 px. One boundary stated up front: on this rig, radius and solo area are strongly collinear, so "linear in radius" is the verdict of the preregistered discrimination order — statistically it does not reject the floor-ratio (area-headroom) model, which fits about as well; that unresolved account is on the record in Sections 3.2 and 5.

## 2. Method

The rig is identical to the 2026-12-03 article in every particular: simulator foliage backgrounds (seeds 7001–7006), a single bud drawn live with _draw_bud (centre jitter ±60 px), a solid leaf-coloured disc drawn last (pre-run assertion that its petal-mask pixel count is 0; measured 0), the detector at defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN), the same three accounts (fragment / mask / end-to-end), and the same definitions of dc*, transition band, safe line and bite*. Only three things change:

- Five radii r ∈ {9, 11, 13, 15, 18}; disc radii still rc ∈ {12, 24, 36}.
- The dc grid: expected dc* extrapolated from the two old points as dc*_exp = rc − 6 + 0.75×(15 − r); step 1 inside [dc*_exp − 10, dc*_exp + 12], step 3 outside, from 0 to r+rc+9. Six repetitions per cell (backgrounds and directions cycling), as before.
- The discrimination order frozen in the preregistration: proportional first (range of bite*/2r ≤ 0.08), then linear in r (all fit residuals ≤ 2), then floor-ratio (residuals ≤ 2 and better than linear); stop at the first hit; if none hits, report the five-point table only.

Solo references measured in-run: solo contour area medians 148.0 / 261.0 / 349.5 / 454.0 / 601.5, floor ratios 1.23 / 2.18 / 2.91 / 3.78 / 5.01. The r=11 (261.0) and r=15 (454.0) values match 2026-12-03 digit for digit. Note r=9's floor ratio of 1.23 — its solo area clears the floor by only 28 px, the thinnest headroom of any host in this series. A lone green disc produces zero ≥120 contours at all three radii.

## 3. Measurements

### 3.1 The extinction table at step-1 resolution

| r | rc=12: dc*/bite* | rc=24: dc*/bite* | rc=36: dc*/bite* | bite* median | cross-rc range |
|---|---|---|---|---|---|
| 9 | 14 / 7 | 26 / 7 | 39 / 6 | 7 | 1 |
| 11 | 11 / 12 | 23 / 12 | 35 / 12 | 12 | 0 |
| 13 | 9 / 16 | 21 / 16 | 33 / 16 | 16 | 0 |
| 15 | 6 / 21 | 18 / 21 | 30 / 21 | 21 | 0 |
| 18 | 3 / 27 | 14 / 28 | 27 / 27 | 27 | 1 |

Two things hold at step 1 simultaneously. First, bite*'s disc-radius invariance is harder than in the step-3 era: cross-rc range is 0 at three radii and 1 at two — the feared "tidiness as a sampling artefact" did not materialise; there is no disc-radius effect at the ≥2 px level, and what exists is compressed to ≤1 px. Second, the shape of dc* follows: dc* = r + rc − bite*(r), with bite* a function of r alone, so each curve's extinction line is just a disc-radius shift plus a host-only threshold, with no other term.

### 3.2 Discrimination: proportional is out, linear hits

In the frozen order. Proportional: bite*/(2r) reads 0.389, 0.545, 0.615, 0.700, 0.750 — monotonically climbing, range 0.361, four and a half times the 0.08 tolerance. Out. The two-point impression of "nearly constant ratio" (0.64 vs 0.70) was a two-sample illusion; with five points the ratio nearly doubles. Linear: bite* = 2.22r − 12.7, residuals −0.27, +0.29, −0.16, +0.40, −0.26, maximum 0.40 px, under half the sampling step. Hit, and per the preregistration the discrimination stops there. Fitting each rc column separately changes nothing: slopes 2.22 / 2.32 / 2.31, maximum residual 0.71.

On the record, honestly: the third candidate (floor-ratio) also fits well on its own — bite* against solo-area/120 gives a maximum residual of 0.35, marginally smaller than against r. That is not a flaw in the discrimination order; the two predictors are strongly collinear on this rig (area grows almost quadratically with r, and over five points the two fitted curves nearly coincide). The verdict is "linear in r" by the frozen rule, but these five points cannot separate "threshold follows radius" from "threshold follows area headroom" — separating them requires breaking the area–radius binding (same radius, different drawn area, or a changed floor), which this round did not do; see Section 5. What is firmly dead at both ends: the constant model (7 vs 27) and the proportional model (ratio range 0.36).

The slope itself deserves a pause: 2.22 is greater than 2. bite* grows slightly faster than diameter (whose slope is exactly 2) — each extra pixel of radius demands 2.22 extra pixels of bite before extinction. The intercept, −12.7, yields a testable extrapolation: bite* reaches zero at r≈5.7, i.e. a bud that small would die the moment the disc's edge touches it — directionally consistent with r=9's floor ratio of only 1.23, but r<9 is unmeasured, so this is recorded as extrapolation, not conclusion.

### 3.3 Correcting the old account: r=11's dc* is rc−1, not rc−3

Step 1 found two extra fully-extinct cells on each r=11 curve: dc=10, 11 (rc=12), dc=22, 23 (rc=24), dc=34, 35 (rc=36). The 2026-12-03 step-3 grid jumped from dc=9 straight to 12, where the loss rate was already 0.5, and recorded the line at 9. No individual old cell was measured wrong — every sampled loss rate replicates this round — the error is in what a "largest fully-extinct sampled point" definition does on a coarse grid: when the grid step exceeds the fully-extinct tail beyond the last sample, dc* is biased low and bite* biased high, by up to one step. The r=15 curves carry no such debt: their tails happened to land on step-3 sample points (dc*=6/18/30 replicate exactly). P1 is therefore scored half-hit: r=15 exact; r=11's step-1 value rc−1 sits at the top edge of the preregistered ±2 tolerance band — a literal hit, in substance a correction, recorded as such.

### 3.4 Transition bands and the two zero accounts

At step 1, transition bands (dc values with loss strictly between 0 and 1) run 1–5 cells per curve: r=9 gives 3, 3, 1; r=11 and r=13 give exactly 1 everywhere; r=15 gives 2–3; r=18 widens to 2–5 (five cells at rc=24). The cliff is still a cliff, but on the large-bud side a step-1 lens shows the beginnings of a slope. One non-monotonicity, recorded as found: on the r=15, rc=24 curve the loss rate reaches zero at dc=20 (the safe line) yet returns to 0.167 at dc=21 — single-trial sampling noise at six repetitions; it changes neither dc* nor the safe line, but single-cell readings at a band's edge should not be treated as precise quantities.

The migration and false-positive accounts stay at zero: across 2,766 trials the migrated rate is 0 and total end-to-end FP is 0 — including r=18 (solo area 601.5, still clear of the 900 migration line). For buds under differently-coloured occlusion, the damage account still contains exactly one entry: FN.

### 3.5 Prediction scorecard

- P1 (step-1 anchor replication): half-hit. r=15's three dc* values land exactly on rc−6; r=11 measures rc−1, at the top edge of the ±2 band around the old value — literally inside tolerance, in substance a correction (Section 3.3).
- P2 (bite* monotone in r): full hit. Medians 7 < 12 < 16 < 21 < 27 strictly increase; each rc column strictly increases too.
- P3 (form discrimination): under the frozen order, proportional is out (range 0.361 > 0.08) and linear hits (max residual 0.40 ≤ 2): the form is linear, slope 2.22, intercept −12.7. The collinear floor-ratio alternative is disclosed in Section 3.2.
- P4 (cross-rc bite* range ≤ 2): full hit. Ranges are 1, 0, 0, 0, 1 across the five radii — disc-radius invariance survives step 1; the tidiness was not a step artefact.
- P5 (transition band ≤ 5 cells): full hit. Maximum 5 cells (r=18, rc=24); the rest are 1–4.
- P6 (migration and FP stay zero): full hit. Migrated 0, FP 0; r=18 triggers no migration.

## 4. Analysis and Trade-offs

Three takeaways.

First, **occlusion safety distances now have a closed form**: on this rig, dc*(r, rc) = rc + r − (2.22r − 12.7) = rc − 1.22r + 12.7, with interpolation residuals ≤0.4 px for r in 9–18. Inspection grading no longer needs a dense extinction scan per size: measure two radii, fit the line, interpolate the rest. But the line is this pipeline's number (kernel 7, this colour interval, this drawing construction) — on another system, re-anchor two points before using it; do not transplant the slope.

Second, **thresholds defined as extreme sampled points inherit the sampling step as a one-sided bias**. This round's correction was exactly 2 px, under the step of 3, and its direction was predictable: the largest fully-extinct point can only sit on a sample, so the fully-extinct tail between samples is never measured. Any threshold defined as "the largest/smallest sample satisfying a condition" (extinction lines, closure points, band edges) must be reported together with its sampling step — the step is its systematic-bias bound. Every step-3 dc* in this series should be read as "the true value lies between the reported value and the reported value + 3".

Third, proportional intuition is unreliable for thresholds. bite*/diameter climbing from 0.39 to 0.75 means a rule of thumb like "six-tenths of the diameter bitten means death" misdraws the line at both ends: far too wide for small targets (r=9 dies before four-tenths) and too narrow for large ones. The functional form of a size-dependent threshold has to be measured — even five points suffice, and this round is the standing example of the illusion two points can create.

No new deployment cost: all three are acceptance and grading conventions; the detector is untouched.

## 5. Limitations and Open Problems

- The linear and floor-ratio models remain unseparated: area and radius are bound by the drawing construction (area ≈ disc area × fill factor), and five points cannot split them. Splitting them needs one variable broken: same radius with a different drawn fill (change the semi-axis ratio), or a re-run of all five radii at a changed min_area floor — the latter would also test whether the slope moves with the floor, and is enough to seed a follow-up topic.
- r=9 and r=18 lie outside the simulator's bud interval (11–16): the drawing function's behaviour at out-of-interval radii has no independent validation. Their solo areas (148.0, 601.5) are plausible and their curves are continuous with the three interior points, but the extrapolation identity stands.
- The line is supported only for r ∈ [9, 18]; the intercept's zero at r≈5.7 is extrapolation, unmeasured; beyond r=18, solo area approaches 900 and the migration account may open a new page, possibly changing the regime.
- Six repetitions per cell still leave single-cell loss-rate noise around ±0.17 at band edges (cf. the dc=21 relapse); dc* uses the fully-extinct / fully-safe ends and is insensitive to that noise, but transition-band widths are only precise to ±1 cell.
- All evidence remains this simulator's: 2.22 and −12.7 are this pipeline's numbers. What transfers is the discrimination method and the step-bias reading.

## 6. References

1. Prior work: Guangyi Zhao, "The Extinction Line Widened by Only 3 Pixels, but the Bite Threshold Differed by 7" (2026-12-03) — the two-point bite* measurement (14 vs 21), the unresolved functional form, and this article's topic; this round corrects its r=11 dc* and bite* (step-3 grid undersampling) and replicates r=15 exactly. "A Leaf Covering It Reports Nothing" (2026-11-17) — the original single-host differently-coloured occlusion rig.
2. Code under test: Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud, LEAF_BASE) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under data/ in this project and mirrored to the tech-deep-dives repository): 2026-12-16-bite-threshold-prereg.md (preregistration with factor table, discrimination order and P1–P6), 2026-12-16-bite-threshold-bench.py, 2026-12-16-bite-threshold-bench.json (461 cells, 2,766 trials, all three accounts per trial), 2026-12-16-bite-threshold-posthoc.py and 2026-12-16-bite-threshold-posthoc.json (per-curve dc*/bite*, five-point fits and discrimination worksheet).

---

Author: Guangyi Zhao. The experimental design, code and data in this article are clean-room work of my own: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
