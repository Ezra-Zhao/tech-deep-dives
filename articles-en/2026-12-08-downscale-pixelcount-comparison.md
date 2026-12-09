# Switching Rulers on the Way Down: Pixel Counting in the Zoom-Out Direction — Drift Mostly Vanishes, but the Buds It Saves Stop at s = 0.15

Author: Guangyi Zhao

## 1. Background

In the previous article (2026-12-07) I replaced the area measure with pixel counting and proved one thing in the zoom-in direction (s > 1): most of contourArea's drift is the ruler's own account. Reading the same masks with both measures in parallel, the pixel-count increments on the no-morphology base arm were exactly 0.00 for seven shapes. But that article booked an explicit limitation: the zoom-out direction (s < 1, the P route, native small frames) was untested. The zoom-out ledger is not the mirror of zoom-in. Back on 2026-10-20 I measured bud contour areas shrinking systematically when scaled down, to −32.7% at worst; on 2026-12-06 I measured small-scale contour areas landing in runs of half-integers (4.0, 5.5, 6.0) that collide with the integer area floor, so the floor's rounding mode (round/floor/ceil) could flip 22 buds.

This round answers two questions. First, does the negative zoom-out drift survive a switch to pixel counting, and how much of it is left — does it mostly vanish as it did going up, or is the dominant term the real loss of mask pixels eroded by downscaling? Second, at detector level, with every threshold number unchanged and only the area measure swapped, what happens to bud recall, clutter leakage, and the rounding-mode dispute? The preregistration was frozen before the run (data/2026-12-08-downscale-pixelcount-prereg.md, predictions P1–P6); misses are owned in Section 5.

The headline: on the single-shape bench, zoom-out drift also mostly vanishes under pixel counting (no-morphology mid-band pooled increments −3.7% to +1.3%, against −33.4% to −13.5% for contourArea) — the downhill drift is mostly the ruler, not the image. At detector level the win is not free: pixel areas are systematically larger, so bud recall at s = 0.15 rises from 0.2763 to 0.5658 (+22 buds), at the cost of true sub-floor clutter leakage rising from 1 to 5 at the same scale and lower cluttered-image precision everywhere; and at s ≤ 0.12 the two arms agree on every single number — where morphology has already killed the buds, no ruler brings any back. The rounding dispute mostly dissolves under pixel counting, but not in the way I preregistered (Section 3.3).

## 2. Method

Both parts ran in one batch on the same detector code (Bloom-Counter's HSV segmentation plus morphology pipeline), with the two area measures read in parallel off the same masks.

Part A is the single-shape isolation bench, verbatim from 2026-11-20/12-07: 240×240 green background, one pink shape centered, 8 shapes (circle6, square11, triangle17, pentagon10, hexagon7, diamond16, circle12, square21) × 16 replicates, same rng (7000+rep). The only directional change is the scaling: whole-image INTER_AREA downscaling to native small frames, s ∈ {1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.22, 0.15}; two morphology arms — full (kernel odd(7s), minimum 3, close then open) and none. Every reading records both contourArea and the pixel count of the connected component containing the center; normalized values are reading/s², and drift is taken against each measure's own s = 1 median.

Part B is the detector-level comparison, verbatim bench from 2026-12-04/12-06: the original 4 scenes (seeds 101/202/303/404, 210 targets) plus 256 clutter items planted by the same procedure, planted first and then downscaled by INTER_AREA, s ∈ {0.30, 0.22, 0.18, 0.15, 0.12, 0.10}. Both arms use identical nominal thresholds — floor round(120·s²), class threshold round(900·s²), kernel odd(7s): the CA arm is the stock detector (contourArea); the PX arm swaps only the area measure for the connected-component pixel count, leaving bounding boxes and labeling untouched. Inside the PX arm I also swept the floor rounding mode (round/floor/ceil). Scoring follows the established per-target center matching; true sub-floor leakage counts detected visible-color clutter items with nominal area < 120 (112 items).

## 3. Measurements

### 3.1 Part A: downhill drift mostly vanishes under pixel counting too

No-morphology arm, pooled medians over the mid band (s ∈ {0.5, 0.4, 0.3}) relative to each measure's own s = 1:

| Shape | contour Δ | pixel Δ | contour s=1 bias | pixel s=1 bias |
|---|---|---|---|---|
| circle6 | −27.1% | −1.7% | −15.1% | −0.1% |
| square11 | −33.4% | −2.3% | 0.0% | +19.0% |
| triangle17 | −26.2% | +1.3% | +3.1% | +22.7% |
| pentagon10 | −19.1% | −3.7% | +0.3% | +11.9% |
| hexagon7 | −26.0% | −3.5% | −0.2% | +15.5% |
| diamond16 | −26.5% | −0.7% | 0.0% | +13.3% |
| circle12 | −13.5% | −2.0% | −9.8% | −2.5% |
| square21 | −18.4% | −3.6% | 0.0% | +9.8% |

Pixel |Δ| is smaller than contour |Δ| for all eight shapes, and the magnitude drops from two digits to one. Per scale (none arm, normalized medians): square11's contour reading falls from 121.0 at s = 1 to 66.7 (s = 0.3) and 41.3 (s = 0.22), while its pixel reading moves 144.0 → 133.3 → 124.0; circle6's contour falls 96.0 → 55.6 (s = 0.3) while pixel moves 113.0 → 111.1. So the "zoom-out area shrinkage" booked on 2026-10-20 is, on the isolation bench, mostly contourArea's polygon inset being amplified — vertices sit on boundary-pixel centers, and the smaller the polygon, the larger the perimeter-to-area ratio and the inset's share. Pixel counting has no such step; its downhill ledger is only rasterization and thresholding loss, an order of magnitude smaller.

Two caveats belong on the record immediately. First, the pixel measure's "stability" is relative to its own s = 1 baseline, and that baseline is itself biased (square +19.0%, triangle +22.7%, the same inclusive-endpoint drawing account as 2026-12-07 — pixel counts run systematically above nominal area). Small drift is not accuracy: any calibration reference must be measured at s = 1 in the same measure, never filled in with nominal values. Second, on the full arm (with morphology) the pixel Δ returns to −21.9%…−1.8% (square11 −21.9%, circle6 −16.9%): closing and opening genuinely rewrite small-frame masks, and no ruler rescues a pipeline effect — the same direction as Part A's P5 counterpart in the zoom-in article. At s = 0.15 the full arm reads nothing for most small shapes under either measure (the kernel has killed the mask), and a few shapes show fragment readings of a handful of pixels (hexagon7's normalized 222.2 is a 5-pixel remnant); that scale is booked as survival, not drift.

### 3.2 Part B: recall rises, leakage follows, the deep band does not move

Clean images, pooled (210 targets: 76 buds, 134 blooms):

| s | CA bud recall | PX bud recall | bloom recall (both arms) | CA clean F1 | PX clean F1 |
|---|---|---|---|---|---|
| 0.30 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| 0.22 | 0.9079 | 1.0000 | 0.9851 | 0.9757 | 0.9928 |
| 0.18 | 0.7632 | 0.9342 | 0.9851 | 0.9476 | 0.9807 |
| 0.15 | 0.2763 | 0.5658 | 0.9851 | 0.8407 | 0.9067 |
| 0.12 | 0.1184 | 0.1184 | 0.9477 | 0.7794 | 0.7794 |
| 0.10 | 0.0132 | 0.0132 | 0.9254 | 0.7375 | 0.7375 |

The buds PX saves are +7 (0.22), +13 (0.18), +22 (0.15); clean-image false positives are identical between arms (1 each, then 3 and 4 at the deep scales), and bloom recall agrees digit for digit at every scale — everything gained is a real bud crossing the floor, bought with neither class migration nor false detections on clean images. The mechanism is Section 3.1's account projected into the detector: on the same mask, pixel area is systematically larger than contourArea, so the batch of small buds the contour measure unjustly kills at the floor (the 2026-12-04 isolation attributed 17 of the 55 buds lost at s = 0.15 to the floor) mostly passes under pixel counting — +22 is even more than 17, so beyond direct floor kills, another batch sitting at the survival/classification edge under contour areas is lifted over by pixel readings.

The cost sits in the cluttered ledger: true sub-floor leakage CA vs PX is 0→6 (s = 0.30), 0→1 (0.22), 0→1 (0.18), 1→5 (0.15), 6→6 (0.12), 2→2 (0.10); cluttered precision for PX is no higher than CA at any scale (worst at 0.30: 0.6542 vs 0.7581), and cluttered F1 at 0.30 actually loses by 7.1 points (0.7910 vs 0.8624) — on clutter-dense images, a floor loosened by one notch lets in clutter worth more (in F1) than the buds it saves. And at s ≤ 0.12 the arms agree on every number (detection totals identical at 139 and 129): per the 2026-12-04 attribution, losses at those scales are almost entirely morphology's account (at 0.10, all 75 lost buds are morphology losses), there is no connected component left in the mask to count, and the feasible band's closure in the deep band is unchanged by the choice of ruler.

### 3.3 Floor rounding: no longer the same dispute

Inside the PX arm: round and ceil agree on every number at all six scales; floor differs only in the leakage ledger, and only at shallow scales — true sub-floor leakage 11 vs round's 6 at s = 0.30, 15 vs 1 at s = 0.22 — while clean-image metrics show no difference among the three modes anywhere; at s = 0.18/0.15 floor's numeric value differs (3 vs 4, 2 vs 3) but results are identical (nobody sits exactly on the boundary value); and at s = 0.10 — the one scale my preregistration bet on — all three modes agree completely.

The reason is simpler and more precise than what I wrote in the preregistration: a pixel area is always an integer, and an integer A passes a real floor F iff A ≥ ceil(F). The rounding dispute therefore collapses into two groups in the PX arm — {round, ceil} (at all six scales here the nominal values' fractional parts make round equal ceil, and both are equivalent to ceil itself) and floor alone, which is equivalent to loosening the floor by a full notch; what floor flips is "components whose area is exactly the floored integer," and at shallow scales that is exactly the densest size band of sub-floor clutter (r = 3–6 items downscaled land in single-digit pixel areas in runs), so floor in the PX arm pays pure cost with zero recall benefit (no clean-image bud area lands exactly on that notch). Compare the CA arm's old ledger (2026-12-06): contour areas take half-integer values, the round/floor boundary band holds buds and clutter alike, and rounding is a real parameter; switch the measure and the boundary band's population changes, leaving only floor's leakage account. Deployment conclusion: under pixel counting, write the floor as ceil(120·s²) and close the round/floor discussion — but that alone is not a reason to switch measures; Section 3.2's precision ledger still stands.

## 4. Analysis and Trade-offs

Combined, the zoom-out area ledger has three layers. The top layer is the ruler's account: contourArea's polygon inset grows as shapes shrink, it dominates drift on the isolation bench, and switching to pixel counting mostly zeroes it — both directions now have same-mask dual-measure direct evidence, not inference by elimination. The middle layer is the calibration account: pixel counting drifts little but its own baseline bias is large and shape-dependent (s = 1 bias −2.5% to +22.7%), so adopting it demands re-deriving the whole threshold set in the new measure; this round's PX arm deliberately used the contour era's nominal thresholds, so part of its recall gain is simply "the gate effectively loosened" — the same trade as the negative-margin rescue (m = −0.15) of 2026-12-06, implemented differently. The bottom layer is the pipeline account: morphology's small-frame kill rate and mask erosion, which neither direction nor ruler rescues; the digit-for-digit agreement at s ≤ 0.12 is its cleanest evidence.

So the decision is not "which ruler," but "whether to adopt a steadier ruler with a different baseline and recalibrate every threshold for it." How much of Section 3.2's leakage cost a recalibration (floor and class threshold re-derived from pixel-measure s = 1 distributions) would recover, and how much of the recall gain it would keep, was not measured this round — that is the real question for whether the PX route ships, and it matters more than the vanishing drift. Drift vanishing only shows the ruler is worth recalibrating; it does not show that swapping it in wins.

## 5. Limitations and Open Questions

- Prediction ledger: P1 hit (CA-arm bud recall 0.9079/0.2763 and leakage 0/1 at 0.22/0.15, digit-for-digit against 2026-12-06). P2 half-hit: pixel |Δ| was smaller for all eight shapes and compressed to single digits (stronger than the bet of 6/8), but the bet that it would "not vanish as in the zoom-in direction" pointed the wrong way — the none arm also mostly vanishes, and triangle17 produced a +1.3% positive Δ (the "both measures negative" clause missed); the real-loss-dominates picture holds only on the full arm. P3 hit (PX bud recall ≥ CA at every s ≤ 0.22, +22 at 0.15 against the bet of ≥ +10). P4 hit (PX leakage ≥ CA at every scale, cluttered precision ≤ CA at every scale, bloom recall no lower and in fact digit-identical). P5 half-hit: the three modes do collapse to at most two groups, but the grouping is {floor} vs {round, ceil} and the flips appear in the 0.30/0.22 leakage ledger, not at the bet's 0.10 — the preregistration's arithmetic about round vs ceil was right; what it missed was that floor's equivalence class must be computed separately. P6 missed: the clean-F1 difference at 0.18 is +0.0331, slightly over the bet's 0.03 cap, and the cluttered-F1 difference at 0.30 reaches −0.0714; the "deep band closure unchanged" clause holds (0.12/0.10 digit-identical).
- The PX arm was not recalibrated in its own measure: it ran on the contour era's nominal thresholds, so both its recall gain and its leakage cost are mixed with a "gate loosened" component; PX-vs-CA after recalibration is this article's largest open question.
- Part A at s = 0.15, full arm: most shapes have no reading and a few are single-digit-pixel remnants; that scale is booked as survival only. None-arm readings at 0.15 exist but are ~20-pixel masks; conclusions rest on the pooled mid band.
- Part B's class-migration ledger is visible only in net terms: identical bloom recall and clean false positives say migration did not grow net, but per-bud "saved then migrated" offsets cannot be separated from pooled numbers; that needs per-item area accounting (as on 2026-11-19).
- The bench is still synthetic: on real photographs, post-INTER_AREA mask erosion and the clutter size distribution differ, and the pixel measure's baseline bias (the +19% inclusive-endpoint drawing account) is an artifact of synthetic drawing — the s = 1 bias must be re-measured on real images before any of this transfers.

## 6. References

- This round's raw data: data/2026-12-08-downscale-pixelcount-bench.json; post-hoc summary: data/2026-12-08-downscale-pixelcount-posthoc.json; preregistration: data/2026-12-08-downscale-pixelcount-prereg.md; bench code: data/2026-12-08-downscale-pixelcount-bench.py (Part A shares the 2026-11-20/12-07 single-shape bench; Part B shares the 2026-12-04/12-06 detector bench).
- Same line, earlier: 2026-10-20 "Thresholds Are Not Constants" (the original zoom-out contour drift ledger), 2026-12-04 (deep-band closure and loss attribution), 2026-12-06 (floor rounding modes and the half-integer boundary band), 2026-12-07 (pixel-count comparison in the zoom-in direction and the pixel s = 1 bias ledger), all in this repository's articles/ and articles-en/.
- Detector: Bloom-Counter's ColorSegmentationDetector (HSV segmentation + morphology + contourArea); the PX arm is this round's comparison implementation substituting connectedComponentsWithStats pixel counts on the same masks, archived with the bench.

---

Author: Guangyi Zhao. All experiments, code, and text in this article are clean-room work of my own and involve no client information; every number can be rechecked against the accompanying raw data.
