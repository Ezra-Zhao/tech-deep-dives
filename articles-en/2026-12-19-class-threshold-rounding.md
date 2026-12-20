# Nobody Lives Next to This Threshold: Rounding the Bloom/Bud Classification Cutoff Moves Zero Targets

Author: Guangyi Zhao
Date: 2026-12-19
Subject: Bloom-Counter classification-threshold rounding bench (round/floor/ceil of 900·s², six scales, migration direct count, threshold-neighbourhood census)

## 1. Problem and background

Two weeks ago (2026-12-06) I measured the rounding mode of the min_area floor on its own, and the result was startling: the same 1-pixel difference between round and floor flipped 22 buds at s=0.15. That article left one item open: the rounding of the classification threshold, 900·s², was never measured. Intuitively it looked even more worth measuring — min_area rounding flips whether a target survives at all, while threshold rounding flips bud↔bloom migration, and the largest single accident in this line's history was exactly a migration (76 buds reclassified as blooms in the zoom-in direction, 2026-10-26). The threshold's nominal value is also much larger (900·s² vs 120·s²). Would its boundary band hold even more people?

This round isolates the classification threshold: same bench, same images, same min_area and kernel, only the rounding mode of bloom_area_min = 900·s² changes — round (current), floor, ceil — across six scales s≤0.3, with migration counted directly. The headline: **across six scales, clean and cluttered ledgers, 2,358 detections aligned one by one and 4,716 cross-arm label comparisons, the number of flipped labels is zero.** Not "few" — zero. The reason is measured too: at every scale the threshold sits inside an empty zone — the nearest contour below it is 2–27 px away, the nearest above it 3–96 px away (wide at shallow scales, narrow at deep ones). A 1-px rounding difference never reaches the edge of the empty zone. Two rounding questions that look identical have opposite answers; the difference is not the rounding, it is where the threshold stands.

The design was frozen before the run (data/2026-12-19-class-threshold-rounding-prereg.md), with six pre-registered predictions scored at the end: three hit, three missed — every miss was on the side where I bet the band would be populated.

## 2. Method

The bench is verbatim the 2026-12-06 one: the original 4 scenes (seeds 101/202/303/404, 210 targets — 134 blooms, 76 buds) plus 256 planted clutter items by the verbatim recipe (64 per scene); the P route — whole-image INTER_AREA downscale, morphological kernel odd(7s) (edge = max(3, 7s rounded then made odd)), min_area = round(120·s²) identical across arms (the only isolated variable is the classification threshold); scoring verbatim (centre matching, labels must agree). The cross-arm comparison is defined up front: per scale, floor-vs-round and ceil-vs-round (floor and ceil straddle round by at most 1 px, so their mutual comparison follows by transitivity and is not listed separately); at s=0.30 and 0.10 all three arms share one value, so those comparisons are identities and are flagged as such in the totals.

Scale grid {0.30, 0.22, 0.18, 0.15, 0.12, 0.10}. Nominal thresholds and the three modes:

| s | nominal 900·s² | round | floor | ceil |
|---|---|---|---|---|
| 0.30 | 81.0 | 81 | 81 | 81 |
| 0.22 | 43.56 | 44 | 43 | 44 |
| 0.18 | 29.16 | 29 | 29 | 30 |
| 0.15 | 20.25 | 20 | 20 | 21 |
| 0.12 | 12.96 | 13 | 12 | 13 |
| 0.10 | 9.0 | 9 | 9 | 9 |

Structural facts first: s=0.30 and 0.10 are exact integers — two built-in zero controls; the other four scales have at most two distinct thresholds, 1 px apart, so three arms collapse to two. The detector classifies contourArea ≥ bloom_area_min as bloom (ties go to bloom, detector/color_segmentation.py).

Two direct measurements are added. Migration direct count: detections from the three arms on the same image are aligned by (cx, cy) — the threshold cannot change the contour set, so alignment should have no misses — and label disagreements are counted with direction. Threshold-neighbourhood census (post-hoc): per scale, the raw areas of all surviving contours (post-morphology, area ≥ min_area) from clean and cluttered images are pooled, and I report the nearest value below the threshold, the nearest at/above it, and the population of the ±1/±2/±5 bands — a wider view of "is anybody in the band" than the [lo, hi) interval alone.

## 3. Measurements

### 3.1 Replication first

The round arm's clean-image bud recall across the six scales is 1.0000 / 0.9079 / 0.7632 / 0.2763 / 0.1184 / 0.0132 (descending s), identical digit for digit to the 2026-12-06 round arm (post-hoc check: six of six match). The bench did not drift; the zero below is not a broken bench — on this same bench, min_area rounding flipped 22 buds two weeks ago.

### 3.2 Main ledger: all three arms identical at every scale

Clean images (one row per scale; all three arms share these values):

| s | threshold (round/floor/ceil) | detections | of which TP | total recall (TP/210) | bud recall | bloom recall |
|---|---|---|---|---|---|---|
| 0.30 | 81/81/81 | 210 | 210 | 1.0000 | 1.0000 | 1.0000 |
| 0.22 | 44/43/44 | 202 | 201 | 0.9571 | 0.9079 | 0.9851 |
| 0.18 | 29/29/30 | 191 | 190 | 0.9048 | 0.7632 | 0.9851 |
| 0.15 | 20/20/21 | 154 | 153 | 0.7286 | 0.2763 | 0.9851 |
| 0.12 | 13/12/13 | 139 | 136 | 0.6476 | 0.1184 | 0.9477 |
| 0.10 | 9/9/9 | 129 | 125 | 0.5952 | 0.0132 | 0.9254 |

(D detections = TP + FP; FP per scale is 0/1/1/1/3/4. Total recall's denominator is always the 210 ground-truth targets — do not divide detections by it; the two columns differ by exactly the FP.)

Cluttered images have the same shape: precision, F1, detection totals, total clutter pass-through (67/64/61/43/47/26, descending s) and true-subfloor pass-through (0/0/0/1/6/2) are identical across arms at every scale, as is the bloom/bud label composition of clutter detections (the full per-arm ledger is archived per arm in bench.json; the text lists the shared values once). Pre-registered P2 ("survival untouched") holds in aligned form: not merely equal totals, but sets aligned one by one with no misses (migration alignment: 2,358 detections × 2 cross-arm comparisons, missing 0).

### 3.3 Migration direct count: 2,358 aligned detections, 0 flips

In the four non-trivial scales (0.22/0.18/0.15/0.12), floor-vs-round and ceil-vs-round label flips are 0 on clean and cluttered images alike; the two zero-control scales are 0 by construction. The bud-recall and bloom-recall differences between arms are all 0.0000 — the "one rises, the other falls" bookkeeping pre-registered as P5 never appears, because there is no migration to book. P3 ("at least two scales with ≥1 migration") missed, and P4 ("the band is mostly buds") has nothing to stand on (the band is empty, §3.4). I record this plainly: I extrapolated the min_area experience (a crowded band) onto the classification threshold without first measuring the population around it.

### 3.4 The threshold neighbourhood: nearest contours are 2–96 px away

Post-hoc census (clean + cluttered pooled, surviving contours, threshold at the round value):

| s | threshold | contours | nearest below | gap | nearest at/above | gap | in ±1 | in ±2 | in ±5 |
|---|---|---|---|---|---|---|---|---|---|
| 0.30 | 81 | 487 | 54.0 | 27.0 | 177.0 | 96.0 | 0 | 0 | 0 |
| 0.22 | 44 | 468 | 28.0 | 16.0 | 91.5 | 47.5 | 0 | 0 | 0 |
| 0.18 | 29 | 443 | 22.0 | 7.0 | 58.0 | 29.0 | 0 | 0 | 0 |
| 0.15 | 20 | 351 | 14.0 | 6.0 | 39.0 | 19.0 | 0 | 0 | 0 |
| 0.12 | 13 | 325 | 7.0 | 6.0 | 22.0 | 9.0 | 0 | 0 | 0 |
| 0.10 | 9 | 284 | 7.0 | 2.0 | 12.0 | 3.0 | 0 | 1 | 13 |

Three readings. First, the empty band narrows as s shrinks (below: 27→2; above: 96→3), yet even at the deepest scale the ±1 band is empty and the first contour appears only inside ±2 — a 1-px rounding difference reaches nobody at any of the six scales measured. Second, the empty band exists because the classes are size-separated by construction: bud radii are drawn from 11–17 and bloom radii from 30–50 (simulator/generate.py), so the two area distributions are divided by a wide valley, and 900 sits inside that valley (its position within the valley drifts by scale — lower side at shallow scales, near the middle at deep ones; it is not always at the valley floor). Downscaling compresses both classes together, the valley's relative position does not move, and at all six scales the threshold stays inside it. Third, the contrast with min_area is now exact: the floor 120 sits directly on the lower tail of the bud area distribution (bud normalised areas have p5 ≈ 250 with the tail reaching toward 120), so its band is full of people; the classification threshold 900 sits in the empty valley between the classes, so its band is empty. **The same "1 pixel" is a life-and-death line when it lands on a distribution, and an idle spin when it lands in a valley.**

### 3.5 Pre-registration scorecard

P1 (replication and zero controls) hit in full: round-arm bud recall matches 2026-12-06 digit for digit at all six scales, and the s=0.30/0.10 arms are identical item by item. P2 (survival untouched) hit, in the stronger aligned form: sets aligned one by one, 2,358 detections, 0 missing. P3 (migration magnitude) missed: I bet at least two scales would show ≥1 migration; the measured value is 0 at every scale — the error was assuming the band was populated. P4 (direction and composition) missed: on an empty set there is no direction or composition to speak of, and its premise ("the band is mostly buds") is refuted by the post-hoc census — whose status as the deciding evidence is flagged here as post-hoc, not pre-registered: the band is empty, with the bud tail on one side and the bloom head on the other, facing each other across the valley. P5 (one rises, the other falls) missed: with zero migrations the premise (migrations to book) does not hold, and both arm differences being 0 is a trivial non-event, not a half-hit — scored as a miss for a vacated premise. P6 (clutter side) hit in full: clutter pass-through totals and true-subfloor pass-through are identical across arms at every scale.

## 4. Analysis and trade-offs

First, the rounding-effect formula gains its threshold-side half. The 2026-12-06 formula was "effect = boundary-band population × composition"; this round pushes it to the limit: with population zero, the formula returns zero regardless of the nominal value's size — a 900 threshold is not "more important" than a 120 floor, it merely stands farther from the crowd. The deployment consequence is direct, and its scope comes first — it holds for this bench and this distribution: **before debating the rounding mode of any threshold parameter, measure the distance to its nearest samples on both sides**; when the nearest distance exceeds the rounding step (here 1 px), a ±1 px rounding mathematically cannot reach any sample, and that scale's rounding mode can be struck from the parameter table on the spot, no extra experiment needed. On this bench the classification threshold's two-sided distances are at minimum 2 px (below side at s=0.10, twice the step) and 3–96 px everywhere else, so the round mode stays — with the reason upgraded from "no disadvantage found" to "a measured empty band, with a minimum margin of twice the step".

Second, the real source of migration risk is not the threshold's rounding but drift of its nominal value. The 76-bud mass migration of 2026-10-26 happened with an unscaled threshold (fixed 900 against enlarged areas) — a several-fold nominal mismatch, not a 1-px difference. This round separates the two cleanly: rounding (±1 px) has zero effect; nominal drift (the −32.7% area-drift magnitude of 2026-10-20) is where the migration ledger lives. If anyone worries again whether threshold rounding can flip classes, this round's answer is quotable: not on this bench's six scales, because the threshold stands in an empty valley — and that sentence travels only with its premise. On a detector whose two classes overlap in area (real photos, where bud and bloom sizes form a continuum), there is no valley, and the conclusion must be re-measured.

Third, a methodological note: census before betting. P3/P4 missed because I extrapolated the neighbouring parameter's (min_area's) band population onto the classification threshold, while the two parameters sit in completely different places in the distribution. A post-run reflection (labelled as hindsight, not as a judgement I held at the time): the nearest-contour census costs far less than the main experiment, and had it run before pre-registration, "zero migrations at every scale" would have been the prior instead of the surprise. From here on, any topic in this line about a small perturbation of some parameter gets a one-page distribution census attached before the pre-registration bets are placed.

## 5. Limitations and open questions

- The valley is an artefact of this simulator: bud and bloom radius ranges do not overlap (11–17 vs 30–50), which guarantees separated area distributions from the source. In real scenes the two classes are size-continuous, and occlusion and merged contours would fill area into the valley; the classification threshold's band population would then be non-zero and the rounding effect must be re-measured. The transferable part of this round is the method (measure the two-sided nearest distance first), not "threshold rounding is always harmless".
- Only the zoom-out direction (s≤0.3) was measured: in the zoom-in direction (s>1) the threshold's raw value is larger (8100 at s=3), the relative size of ±1 px is smaller, and 2026-10-26 already showed migration there is dominated by the unscaled threshold; the zoom-in rounding effect is inferred smaller by relative magnitude but was not measured, and is labelled inference only.
- The neighbourhood census is post-hoc (its ±k bands and nearest-value definitions were not pre-registered), so cherry-picked definitions are possible in principle; its numbers are recomputable from the full raw areas, and bench and posthoc scripts are archived under the same name prefix.
- The migration alignment key is (cx, cy) rounded to three decimals: the classification threshold does not affect contour geometry, and missing=0 agrees with theory; if the same method is ever applied to a parameter that does move geometry, the key itself must be validated first.
- At s=0.10 the ±5 band already holds 13 contours: the empty band at the deepest scale has narrowed to 2 px below / 3 px above, so if a deeper scale appears, or area drift pushes the distribution toward the threshold as a whole, band population will appear at this scale first — recheck this cell first when a new deep scale shows up.

## 6. References

- Previous work in this repository: "One Pixel, Twenty-Two Buds" (2026-12-06, the full min_area rounding ledger and this topic's source), "Zooming In Is the Easy Direction" (2026-10-26, the 76-bud migration under an unscaled threshold), "A Threshold Is Not a Constant, It Is a Function of Distance" (2026-10-20, area drift and the classification threshold's failure order) — same scenes, seeds and planting recipe.
- This round's pre-registration, bench script and raw data: project data/2026-12-19-class-threshold-rounding-prereg.md (frozen before the run, with the three-arm definitions and six predictions), data/2026-12-19-class-threshold-rounding-bench.py, data/2026-12-19-class-threshold-rounding-bench.json (six scales × three arms in full, migration direct counts and the boundary-band census), data/2026-12-19-class-threshold-rounding-posthoc.py and data/2026-12-19-class-threshold-rounding-posthoc.json (replication check and threshold-neighbourhood nearest values).
- Bloom-Counter repository (MIT, detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter — detector/color_segmentation.py (bloom_area_min and the ≥ rule); simulator/generate.py (bud radii 11–17, bloom radii 30–50).
- OpenCV documentation: findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator, clutter planting and measurement scripts were written by the author, and the experiments ran on locally generated synthetic data. No client data, client images or identifiable information are involved.
