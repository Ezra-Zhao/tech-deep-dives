# There Is No Narrow Band: Measuring BLINDRAW's Fragmentation Transition — the −55% Plateau Runs to 0.85, and 0.8 Is Only Its Last Step

Author: Guangyi Zhao

## 1. Problem and background

In my 2026-11-26 article, BLINDRAW's error at s=0.8 was about −20% (−19.99% and −19.96% in two pools), while the other three points in the same healthy band (0.65, 0.4, 0.35) sat near +5%. I called 0.8 a "partial-fragmentation transition band" and left an account open in the limitations: how wide is that band — which side of its upper edge do 0.9 and 0.85 fall on, and are 0.75 and 0.7 already out of it? Unmeasured. The deployment advice "avoid that distance band" therefore had a direction but no width.

This article measures the band. The headline, including the half I bet wrong: **there is no narrow band centred on 0.8.** On the pooled curve, a full-fragmentation plateau near −55% runs from s=1.0 all the way down to 0.85; the −18.9% at 0.8 is not the floor of an isolated band but the last step down from that plateau toward the healthy zone, and from 0.75 the error is back on the +5% healthy plateau. In other words, the 2026-11-26 sampling (points at 0.8 and 0.65, a 0.15 gap between them) made me mistake the edge of a staircase for an isolated band. Of seven preregistered predictions, the upper edge (P1) and the composition direction (P6) missed; the depth replication (P2) and the per-scene spread (P5) hit. Section 4 accounts for each.

The deployment prescription changes accordingly: what must be avoided is not "around 0.8" but **the whole range s≥0.80** — BLINDRAW has no trustworthy point there, from −55% to −19%. Trust resumes at pooled 0.75, but per scene two scenes are already out at 0.8 while one is still at −58.6% at 0.85; single-scene exit points scatter far more than the pooled curve suggests (Section 3.3).

## 2. Method

The preregistration was frozen to disk before any run (data/2026-12-11-raw-fragmentation-band-prereg.md), including the band definition, the fine scale grid and predictions P1–P7; misses are owned in the text.

Only BLINDRAW is measured, with the definition unchanged across this series: no morphology, connected-component pixel areas (connectedComponentsWithStats), a blind 2-means split taking the upper cluster's median, the legacy reference 3718.5 (calibrated 2026-10-25), ŝ = sqrt(upper median / reference). The BAD line remains |relative error| > 10%.

The band definition was frozen as: a point is in-band when its error is below −5%; the entry point is the first in-band point scanning down from s=1.0; the exit point is the first point at or above −5% after entry; width = entry − exit. One consequence I did not think through before freezing: this definition merges the s=1.0 full-fragmentation zone and the 0.8 partial point into a single "band". Section 3.1 reports the curve's actual shape separately rather than hiding behind the definition; the definition's own account is settled in Section 4.

The new data are 8 scenes never used in any earlier article, standard composition, 420 targets in total (268 blooms, 152 buds): pool A seeds 21111 (34,20), 22112 (30,17), 23113 (37,21), 24114 (32,18); pool B seeds 25115 (35,19), 26116 (31,18), 27117 (36,20), 28118 (33,19) — nominal blooms and buds in parentheses; actual placed counts matched nominal in every scene, no drops. The scale grid is refined to 10 points: 1.0, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.60, 0.50. Composition covariates are recorded per scene from generator ground truth: bloom-radius mean and standard deviation, and the share of large blooms with r≥42. Petal count is drawn inside the generator and not recorded in ground truth, so that dimension cannot be measured this round; it is listed under limitations. As a mechanism quantity I also record, per scale, the ratio of raw connected components to true target count (the fragmentation index), to see whether it tracks the error curve.

## 3. Measurements

### 3.1 The pooled curve: plateau, one step, healthy zone — three segments, not a band

| s | Pooled error | Fragmentation index |
|---|---|---|
| 1.0 | −54.97% | 1.879 |
| 0.95 | −55.28% | 1.976 |
| 0.90 | −55.26% | 1.767 |
| 0.85 | −52.29% | 1.612 |
| 0.80 | −18.87% | 1.386 |
| 0.75 | +4.87% | 1.117 |
| 0.70 | +5.16% | 1.093 |
| 0.65 | +4.85% | 1.026 |
| 0.60 | +5.05% | 1.000 |
| 0.50 | +5.04% | 1.000 |

The curve has three segments. First, a plateau: from s=1.0 to 0.85 the error is pinned near −55% (total range only 3 points) — petals separated in the raw mask, the upper-cluster median dominated by fragments. This is the same full-fragmentation zone earlier articles measured at s=1.0 (−52% to −58%); nobody had walked two steps further down. Second, a single step: s=0.80 at −18.87%, replicating 2026-11-26's ≈−20% (P2 hit). Third, the healthy plateau: from 0.75 the error returns to +4.9%…+5.2%, continuous with the +5% line of 2026-11-26's other healthy points, flat all the way to 0.50.

Under the frozen definition, the band's entry is 1.0, its exit 0.75, its width 0.25 (under a −10% sensitivity line, entry and exit are unchanged and the width is again 0.25). But that 0.25 must not be read as "keep 0.1 of margin on each side of 0.8". It reads: from native resolution down to 0.75, BLINDRAW is untrustworthy throughout, differing only in depth. The prescription is one-sided: **do not trust BLINDRAW at s≥0.80; the healthy zone of the existing per-band trust rules starts at s≤0.75.** There is no upper edge to slip past and resume.

The fragmentation index tracks the error but not synchronously. It peaks at 0.95 with 1.976 (830 components for 420 true targets), higher than 1.0's 1.879 — P7's "highest at 1.0" missed literally. It then falls monotonically, 1.386 at 0.80 against 1.026 at 0.65, reaching 1.000 from 0.60. Yet between 0.85 and 0.80 the error jumps from −52% to −19% while the index only moves 1.612→1.386: the upper median recovers as soon as large fragments can sustain the upper cluster, while the index has to wait for fragments to actually merge. Using the index as an error proxy understates the speed of recovery.

### 3.2 The 0.8 point: replicated, and it is a step, not a band

Pooled s=0.80 is −18.87%, inside the preregistered −25%…−15% window (P2 hit), corroborating 2026-11-26's −19.99%/−19.96%. Its nature is now clear: it is the only intermediate sample between plateau and healthy zone — 0.85 is still −52.29%, 0.75 is already +4.87%, and 0.80 sits exactly on the mass-merging point of the petal fragments. With a 0.05 grid step, "the staircase has one step" is a statement at grid resolution; whether the true drop between 0.85 and 0.75 is one steep fall or finer steps at 0.82/0.78 is beyond this grid and is listed under limitations.

### 3.3 Per scene: exit points scatter over 0.15, the 0.8 spread is 36 points

The pooled curve averages 8 scenes; per scene the picture is far more scattered:

| Scene | Radius mean | Large share | s=1.0 | s=0.85 | s=0.80 | Exit |
|---|---|---|---|---|---|---|
| 21111 | 40.32 | 0.559 | −52.1% | −25.6% | +9.8% | 0.80 |
| 22112 | 41.43 | 0.567 | −55.0% | +8.0% | +9.5% | 0.85 |
| 23113 | 39.46 | 0.405 | −52.0% | −52.4% | −21.3% | 0.75 |
| 24114 | 38.91 | 0.281 | −54.9% | −38.7% | −26.5% | 0.75 |
| 25115 | 39.23 | 0.429 | −55.0% | −55.5% | −15.4% | 0.75 |
| 26116 | 38.97 | 0.323 | −55.1% | −21.6% | −18.9% | 0.75 |
| 27117 | 38.92 | 0.417 | −25.6% | −25.5% | −1.3% | 0.80 |
| 28118 | 39.58 | 0.424 | −58.2% | −58.6% | −19.3% | 0.75 |

Three things are worth recording. First, per-scene error at s=0.80 runs from −26.5% to +9.8%, a 36.3-point spread (P5 predicted at least 10 points; hit, by a wide margin) — at the very same scale, two scenes are fully healthy while five are still below −15%, so the pooled −18.9% averages two different states, and anyone applying the pooled number to a single site will be wrong. Second, exit points scatter from 0.75 to 0.85: scene 22112 is already +8.0% at 0.85, while 23113 and 28118 are still −52% and −59% there. Third, scene 27117 is an outlier: even its s=1.0 plateau is only −25.6%, half the depth of the others — plateau depth itself varies by scene; −55% is not a constant.

The composition relation points opposite to the preregistration (P6 missed): per-scene s=0.80 error correlates positively with large-bloom share (Spearman ρ=+0.81), radius mean (+0.55) and radius standard deviation (+0.60) — scenes with more large blooms have *less* negative error at 0.8 and exit earlier. Before the run I guessed that large blooms' petal spacing scales up and resists merging; the data say the reverse. The only explanation I can offer afterwards is explicitly unproven: large blooms have large petals, so at s=0.8 the gaps between petals are narrow relative to petal area and INTER_AREA merges neighbouring petals sooner, letting the upper median recover first. With only 8 scenes, these correlations are a lead, not a conclusion; a follow-up should preregister a stratified design on large-bloom share.

## 4. Analysis and trade-offs

The seven preregistered predictions, accounted one by one:

- P1 missed. I predicted 0.90 within ±5% and 0.85 already below −5%, putting the band's upper edge between 0.85 and 0.90. Measured: −55.26% at 0.90 and −52.29% at 0.85 — both on the full-fragmentation plateau. The cause is plain: I assumed without a single supporting data point that the −20% at 0.8 was an isolated band and the plateau would have ended by 0.9; that assumption was an artefact of 2026-11-26's sparse sampling (no points between 0.8 and 0.65, and only the −52% at 1.0 above).
- P2 hit in full. Pooled 0.80 at −18.87%, inside −25%…−15%; the ≈−20% replication stands.
- P3 hit in full, with an earlier exit than predicted. I predicted 0.65 back at or above −5%; measured +4.85%, and the actual exit already happens at 0.75.
- P4 hit literally, reading corrected. Under the frozen definition the width is 0.25, not above the predicted 0.25 — but the "band" starts at 1.0 and is a one-sided exclusion zone, not a two-sided narrow band; the text has rewritten the prescription on the three-segment curve, and "width 0.25" must not be quoted on its own.
- P5 hit in full. The per-scene 0.80 spread is 36.3 points, far beyond the predicted 10.
- P6 missed, direction reversed. Measured correlations are positive (large-bloom share +0.81); the mechanism guess is falsified, and the post-hoc explanation is marked unproven.
- P7 half hit. The index's overall decline with falling s, and 0.80 above 0.65, hold; "highest at 1.0" missed — the peak is at 0.95 (1.976 vs 1.879).

Three conclusions for deployment. One: BLINDRAW's exclusion zone is the whole s≥0.80 range, not a narrow band around 0.8 — within it, a −55% plateau occupies four grid points and a −19% step one point, with no trustworthy reading anywhere. Two: the healthy-side entry is 0.75 pooled, but per-scene exits scatter over 0.15 (0.75–0.85), so for single-scene deployment 0.75 is only a pooled statement; the conservative practice is to still require corroboration from the other two votes or the marker guard at 0.75, stacked on the existing per-band trust rules. Three: the fragmentation index (components over target count), where a target count is available for comparison, works as a coarse alarm for badness: every point with index above ≈1.3 had error at or below −19% (all five points from 0.80 to 1.0), but by the time the index is back near 1.1 the error has already recovered — the index can report bad, not good.

## 5. Limitations and open questions

First, the 0.05 grid step: the shape of the drop between 0.85 and 0.75 (one steep fall or several finer steps) is unresolved; pinning an entry at a precision like 0.78 needs a separate 0.02-step round. Second, the composition correlations rest on 8 scenes whose covariates are mutually correlated (large-bloom share and radius mean have a common source), so P6's reversal is a lead only; and petal count — the direct fragmentation variable — is not recorded in the generator's ground truth and was not measured at all this round. That is the largest unmeasured dimension. Third, the fragmentation index uses the true target count as its denominator; real deployment has no ground truth and must approximate it from the other estimators' counts, and the index's usability in that deployment form was not tested here (the 2026-11-28 count-guard article measured an adjacent question under a different definition; the two are not interchangeable). Fourth, the band definition was frozen at the −5% line; that the −10% line leaves entry and exit unchanged is a coincidence of this curve's steepness, not evidence that width is threshold-independent. Fifth, everything holds only for this simulator's profile: real-field petal shapes and overlaps are far more complex, and neither plateau depth nor step position transfers.

## 6. References

- This round's preregistration: data/2026-12-11-raw-fragmentation-band-prereg.md (frozen before the run; band definition, grid, P1–P7).
- This round's raw data: data/2026-12-11-raw-fragmentation-band-bench.json (per-scene per-scale RAW areas, upper medians, errors and fragmentation indices, plus the pooled curve); summary: data/2026-12-11-raw-fragmentation-band-posthoc.json; bench: data/2026-12-11-raw-fragmentation-band-bench.py and data/2026-12-11-raw-fragmentation-band-posthoc.py.
- Predecessors: 2026-11-26, "Recalibrating All Three Estimators" (the ≈−20% at s=0.8 and the open "transition-band width unmeasured" account); 2026-11-05, "Three Votes, Take the Median" (BLINDRAW's pooled −26.64% at s=0.8 in holdout set two); 2026-10-25, "Can You Trust an Estimated s?" (the original calibration of reference 3718.5 and the BLINDRAW definition).
- Generator and detector source: the Bloom-Counter repository, simulator/generate.py and detector/color_segmentation.py.

---

Author: Guangyi Zhao. The experimental design, bench code and data in this article are the author's own clean-room work, produced with the author's own simulator-generated images; no customer data or third-party restricted material is involved.
