# Turn the Kernel All the Way Down and You Reach 0.61; Change the Route and You Are Back at 1.00: A Three-Arm Deep-Scale Comparison — With a Correction to the Previous Loss Attribution

Author: Guangyi Zhao
Date: 2026-12-17

## 1. Problem and Background

The 2026-12-04 article measured the downscale feasibility band all the way to closure: below s=0.15 no floor margin satisfies recall and leakage at once, and baseline bud recall is down to 0.2763 (s=0.15) and 0.0132 (s=0.10). Using a 1-pixel-floor isolation it attributed the losses — 38 of the 55 lost buds at s=0.15 were "morphology losses", and all 75 at s=0.10 — and left one explicit open question: the kernel floor of 3 is an engineering floor of the odd(7s) route, not a physical one; if deep scales switched to kernel 1 (no morphology) or to upscaling back to the original size first (the U route), morphology losses should fall back sharply, and the deep-scale fix most likely lives at the route layer, not the parameter layer. This article settles that question (pool item 42; preregistration data/2026-12-17-deepdown-kernel-prereg.md, frozen before the run, with the three arms and P1–P7).

The conclusions come in three layers. First, the route-layer verdict holds, more cleanly than preregistered: the U route (INTER_LINEAR upscale back to full size, original parameters) posts bud recall of 1.000 / 0.9868 / 0.8289 across the three scales, clearly above the kernel-1 arm (0.6053 / 0.3290 / 0.3684) and the P baseline (0.2763 / 0.1184 / 0.0132); the frozen P7 criterion passes at all three scales. Second, kernel 1 is not useless — at s=0.15 it lifts recall from 0.2763 to 0.6053 — but it only recovers the morphology account, and the dominant loss account rotates upstream as s shrinks: the deeper the scale, the more buds are lost at the colour-segmentation step, before morphology ever runs. Third, that forces a correction to the previous article's bookkeeping: its isolation had only one gate, after morphology, so "no containing contour" was booked wholesale as morphology loss. With a second gate on the raw mask (before morphology), only 25 of those 38 are truly morphology kills; the other 13 have no containing contour in the raw mask either — they are segmentation losses. At s=0.10 the correction is total: of the 75 booked as "all morphology", 68 are segmentation losses and morphology accounts for 7. The previous article's headline numbers (recall, band closure) are unaffected; only the naming of the loss composition changes. Section 3.3 carries the correction.

## 2. Method

Scenes, clutter and scoring are verbatim from 2026-12-04: the original 4 scenes (seeds 101/202/303/404; 210 targets, 134 blooms, 76 buds); clutter planted with the same rng/plan/placement rules (64 per scene, 256 total: 112 true sub-floor, 16 nominal-121 r=6 squares, 64 mid, 32 large, 32 blue controls), planted at s=1 and then downscaled as a whole with INTER_AREA; the evaluate/pooled scoring is byte-identical. The scale grid is {0.15, 0.12, 0.10}, the three scales named in the pool item.

Three arms, everything else identical to P unless stated:

- **P (baseline)**: native small frame, min_area = round(120·s²) floored at 1, bloom_area_min = round(900·s²), kernel odd(7s) floored at 3 (3 at all three scales).
- **K1 (kernel-1 control)**: native small frame, same thresholds, kernel set to 1. Verified against the source before the run: the CLOSE/OPEN at detector/color_segmentation.py lines 67–71 are the identity under a 1×1 elliptical kernel, and a spot check on 50 random binary masks confirmed pixel-identical output (50/50). Kernel 1 in this implementation is strictly "no morphology", not an approximation.
- **U (route control)**: the native small frame upscaled back to 1280×960 with INTER_LINEAR, original parameters (120 / 900 / kernel 7), ground truth scored in original-image coordinates. This is the main interpolation of 2026-10-24; CUBIC/NEAREST are not run here (see Limitations).

The isolation is this round's methodological increment. Where 2026-12-04 gated only after morphology, each bud now passes three gates: (1) no containing contour (area ≥ 1) in the raw mask (colour segmentation output, before morphology) → segmentation loss; (2) present in the raw mask, absent after morphology → morphology loss; (3) present after morphology but below the arm's effective floor → floor loss; (4) otherwise, body survival. P and K1 are measured on the native frame (kernels 3 and 1), U on the upscaled frame (kernel 7, floor 120). The attribution pipeline carries a self-check: K1 has no morphology, so its morphology loss must be exactly 0 or the whole run is void — it is 0 at all three scales. Timing is the median full detect time over the 4 clean images per arm per scale, an order-of-magnitude reading only.

## 3. Measurements

### 3.1 Replication anchor: P matches to the digit

P's clean-image bud recall is 0.2763 / 0.1184 / 0.0132 (s = 0.15 / 0.12 / 0.10), digit-for-digit the m=0 values of 2026-12-04; bloom recall is 0.9851 / 0.9477 / 0.9254 — large targets still live well at deep scales; the collapse remains small-target-only. The bench has not drifted, and the three arms splice directly onto the previous article.

### 3.2 The main table: U dominates, K1 only beats P

Pooled clean images (210 targets, 76 buds):

| s | arm | bud recall | bloom recall | F1 | precision |
|---|---|---|---|---|---|
| 0.15 | P | 0.2763 | 0.9851 | 0.8407 | 0.9935 |
| 0.15 | K1 | 0.6053 | 1.0000 | 0.9231 | 1.0000 |
| 0.15 | U | 1.0000 | 0.9925 | 0.9976 | 1.0000 |
| 0.12 | P | 0.1184 | 0.9477 | 0.7794 | 0.9784 |
| 0.12 | K1 | 0.3290 | 1.0000 | 0.8618 | 1.0000 |
| 0.12 | U | 0.9868 | 0.9925 | 0.9928 | 0.9952 |
| 0.10 | P | 0.0132 | 0.9254 | 0.7375 | 0.9690 |
| 0.10 | K1 | 0.3684 | 0.9925 | 0.8656 | 0.9938 |
| 0.10 | U | 0.8289 | 1.0000 | 0.9610 | 0.9850 |

Three readings. First, U's recovery is overwhelming: bud-recall gains over P of +0.7237 / +0.8684 / +0.8157, with a flat full score at s=0.15 — consistent with the 2026-10-24 prior that U's own cliff sits at s≤0.10 and splits by interpolation; LINEAR's 0.8289 at 0.10 lands inside the preregistered P3 interval [0.30, 0.95]. Second, K1's recovery is real but bounded: +0.3290 / +0.2106 / +0.3552 (detection account), passing the P2 thresholds at both gated scales, yet its distance to U widens rather than narrows as s shrinks (gaps 0.3947 / 0.6578 / 0.4605) — the kernel knob is already at the end of its travel in the parameter layer; the remaining losses do not live in the step it controls. Third, K1's s=0.10 detection number needs a discount, for reasons in the next section's body account.

### 3.3 Three-gate attribution: losses rotate upstream as s shrinks (and a correction to 2026-12-04)

Per-bud three-gate attribution (76 buds; P and K1 share frame and segmentation, so their segmentation losses are identical — an internal control of the attribution):

| s | arm | seg. loss | morph. loss | floor loss | body survival |
|---|---|---|---|---|---|
| 0.15 | P | 13 | 25 | 17 | 21 |
| 0.15 | K1 | 13 | 0 | 19 | 44 |
| 0.12 | P | 40 | 30 | 0 | 6 |
| 0.12 | K1 | 40 | 0 | 19 | 17 |
| 0.10 | P | 68 | 7 | 0 | 1 |
| 0.10 | K1 | 68 | 0 | 0 | 8 |
| 0.15 | U | 0 | 0 | 0 | 76 |
| 0.12 | U | 0 | 0 | 0 | 76 |
| 0.10 | U | 0 | 0 | 12 | 64 |

(U is measured on the upscaled frame; its segmentation/morphology gates are at original-image scale.)

First, the rotation. P's loss composition walks upstream as s shrinks: at s=0.15 it is a three-way split (floor 17, morphology 25, segmentation 13); at s=0.12 floor losses vanish (the effective floor has collapsed to 2 and stops blocking anything) and morphology (30) and segmentation (40) share the account; at s=0.10 segmentation takes 68 of 75 losses, 90.7% — once INTER_AREA shrinks a bud to a radius of 1.1–1.7 px, its colour is diluted into the background mix and the mask simply contains no contour for morphology to act on. The 2026-12-04 conclusion "check the loss composition before touching parameters" needs one more step forward: the composition has three accounts, not two, and the third is the deepest-scale one.

Second, the correction. The 2026-12-04 isolation gated only after morphology, so segmentation and morphology losses were merged under the morphology name: its 38 at s=0.15 are this round's 13 + 25, and of its 75 at s=0.10 this round splits out 68 segmentation and 7 morphology (survivor counts 21 and 1 match to the digit; the totals reconcile — only the naming changes). The mechanism judgement built on that naming — "the kernel is the same size as the bud; contours are eroded apart in the morphology step" — still holds at s=0.15, where morphology is genuinely the largest single account; at s=0.10 it does not: there the buds are mostly gone before the kernel ever sees them. That also explains K1's ceiling at s=0.10: removing the kernel can only recover morphology's 7, and body survival goes 1→8; of its detection-account 0.3684 (28/76), 20 are neighbouring contours claimed by the scoring tolerance, not returned bodies. Both accounts are true; any citation of K1's s=0.10 recovery must say which account it uses. The claimed contours are themselves above-floor genuine detections (they count as detection-account TP, not FP) whose centres fall within the bud's scoring tolerance while the bud's own containing contour is absent — the detection account measures "is there a qualifying detection within tolerance", the attribution account measures "is the body contour still there", and the gap between them is not a false positive, so it does not contradict the near-1 clean precision. The same account at s=0.12 is smaller (K1: detection 25 vs body 17, gap 8; P: 9 vs 6, gap 3). U shows a −1 reverse gap at two scales (body 76/64 vs detection 75/63): bodies survive but are not counted under the bud label in the detection account — a classification/matching difference that does not affect the arm ordering.

One bookkeeping detail on the floor account: K1's floor losses at s=0.15/0.12 (19) exceed P's (17/0) — not because kernel 1 raises the floor, but because in P the morphology step kills a batch of contours before the floor ever gets to count them. Gate order decides account ownership, which is exactly why attribution has to gate at every pipeline step in order.

### 3.4 The cost accounts: K1 leaks clutter, U leaks more, only U costs compute

Total clutter passed on planted images (of 256): at s=0.15, P 43, K1 63, U 123; at s=0.12, 47 / 53 / 113; at s=0.10, 26 / 57 / 98. True sub-floor passes move the same way (at s=0.15: P 1, K1 3, U 20 of 112). The two arms read differently. K1's extra passes are the small fragments the kernel used to kill coming back — the same event as its bud recovery, seen from the other side; the first half of preregistered P5 lands. Its second half misses: K1's clean-image precision (1.0000 / 1.0000 / 0.9938) is higher than P's (0.9935 / 0.9784 / 0.9690) at all three scales. The mechanism is in the FP counts: on clean images P has 1 / 3 / 4 FPs against K1's 0 / 0 / 1 — P's morphology does not only kill true contours; its CLOSE step bridges neighbouring fragments into above-floor phantom detections. Remove the kernel and TPs rise while FPs fall, so precision rises from both directions; on this bench, in clean images, CLOSE is a net FP generator. U's pass counts are a different matter: upscaling restores the clutter to original size along with the targets, and passes return to "what the original image would have passed anyway"; planted-image precision of 0.6295–0.6611 is the lowest of the three arms. U is not a free lunch — it buys recall and pays in restored clutter and compute. On compute: median per-image detect time ratios U/P are 17 / 23 / 21 across the scales, K1/P 1.0 / 1.25 / 1.0 — P6 lands; the absolute values this round are small (P ≈ 0.4–0.6 ms, U ≈ 8–10 ms, under this machine's load at the time), so what transfers is the ratio's order of magnitude, corroborating the 5–33× of 2026-10-24.

### 3.5 Preregistration scorecard

P1 (replication) — full hit: P's bud recall at all three scales matches 2026-12-04 to the digit. P2 (K1 recovery) — half hit: on the detection account both thresholds pass (+0.3290 ≥ +0.20 at 0.15; +0.3552 ≥ +0.10 at 0.10), but on the body account the s=0.10 recovery is only 7 buds (1→8, ≈ +0.09), short of the +0.10 line; P2 as preregistered named only "bud recall", i.e. the detection account, so it passes literally — the reviewer flagged scoring that as a full hit as too generous given the 20 tolerance claims, and it is recorded as a half hit, with the body-account gap documented in 3.3. P3 (U recovery) — full hit: 1.0000 ≥ 0.95 at 0.15, 0.9868 ≥ 0.85 at 0.12, 0.8289 ∈ [0.30, 0.95] at 0.10. P4 (morphology share) — miss: P's morphology share of losses measures 45.5% / 42.9% / 9.3%, failing both gates (≥50% at 0.15, ≥80% at 0.10); the error was mine — I took the previous article's merged attribution as the prior at face value and did not anticipate how fast segmentation losses climb as s shrinks; the earlier article's coarse attribution propagated directly into this round's prior, and that linkage is recorded here as it stands. P4's self-check sub-item (K1 morphology identically 0) passes. P5 (K1 cost) — half hit: clutter passes rise at all three scales, but clean precision rises instead of falling. P6 (compute) — full hit. P7 (route-layer criterion) — full hit: U ≥ K1 at all three scales and its gains over P clear the frozen thresholds (+0.30 / +0.30 / +0.20), so "the deep-scale fix lives at the route layer, not the parameter layer" stands under the preregistered criterion.

## 4. Analysis and Trade-offs

First, the deep-scale operating order can now be written as an executable rule (scope pinned down first: "parameter layer" here means the two knobs this round actually tested — the floor and the kernel; untested parameters such as segmentation thresholds are outside the criterion, see Limitations): when input scale falls below s<0.18, change the route first (upscale back to calibration size, then detect) instead of tuning floor and kernel on the native small frame — the best those two knobs offer (kernel 1) trails the route by 0.39–0.66 of bud recall, which is not fine-tuning distance. U's price is also measured: roughly 20× compute, and clutter passes returning to original-image levels. In this counting pipeline, recall going from 0.28 to 1.00 outweighs both prices without suspense. But where the scene itself is clutter-dense and precision is a hard requirement, U's planted-image precision (0.63–0.66) has to be looked at first; do not judge it by the clean-image 1.0000.

Second, attribute losses gate by gate, in pipeline order — this round's most portable method. The previous article's single-gate isolation merged two accounts into one: the totals were right and the name was wrong, and a wrong name fed the next round a wrong prior (P4 missed exactly that way). For any serial pipeline, measuring "is the target still there" before and after each stage costs one contour-containment test per stage; skipping it makes the attribution table look cleaner at the price of shifting the whole composition.

Third, K1's proper place: it is not the deep-scale fix, but it is the attribution probe. The K1-vs-P difference directly reads out the morphology account's ceiling (at s=0.15, 23 of morphology's 25 losses return as K1 body survivals, the other 2 move into the floor account), at essentially zero cost (time ratio ≈ 1). Any small-target pipeline that loses recall at deep scales should run a kernel-1 control before discussing route changes: it turns "how much is morphology" from a guess into a reading — and in this round it is what locks the three-gate attribution's morphology number down via the zero self-check.

## 5. Limitations and Open Questions

- U was tested with INTER_LINEAR only: 2026-10-24 already showed interpolation divergence at s≤0.10 (CUBIC hardiest, NEAREST highest recall but first to leak false detections), so this round's U figure at 0.10 (0.8289) is LINEAR's number; whether CUBIC lifts it further is unmeasured.
- The segmentation account is not yet split internally: of the 68 at s=0.10, how much is INTER_AREA colour dilution and how much is the HSV range's behaviour on mixed pixels was not separated with a resize-interpolation (e.g. NEAREST downscale) or colour-space control — "segmentation loss" is still a merged name, and by this round's own lesson it should be split before it is built on. A related open item: widening the HSV range is itself an untested parameter-layer candidate for recovering segmentation losses; its recovery and false-detection price have no data this round, and the route-layer conclusion of Section 4 does not cover it.
- Timing is a single-run median under this machine's load at the time (only 4 images per arm per scale): the ratio's order of magnitude is credible, the exact values are not; U's memory footprint was not measured.
- Clutter passes are reported pooled and for the true sub-floor stratum only: whether U's passes concentrate in the mid/large strata (i.e. are purely "restored to original behaviour") was not checked stratum by stratum against an s=1 baseline, so U's clutter account is one reconciliation short of closed.
- All numbers remain this simulator's and this pipeline's (INTER_AREA, HSV ranges, kernel floor 3): the closure point, the shares and the ratios do not transfer directly to real photographs; what transfers is the three-arm ordering, the three-gate attribution method, and the "change the route before tuning parameters" operating order.

## 6. References

- Previous work in this repository: "The Band Does Not Narrow Gradually — It Widens, Then Vanishes Whole" (2026-12-04; band closure, baseline recall, and this article's open question; its isolation attribution is refined and corrected in Section 3.3 above), "Upscaling Back to Calibration Size Wins" (2026-10-24; the U route's definition and compute prior), "Thresholds Are Not Constants, They Are Functions of Distance" (2026-10-20; the P/A3 baseline) — same scenes, seeds and planting rules throughout.
- Preregistration, bench script and raw data for this article: data/2026-12-17-deepdown-kernel-prereg.md (frozen before the run; three arms, three-gate attribution, P1–P7), data/2026-12-17-deepdown-kernel-bench.py, data/2026-12-17-deepdown-kernel-bench.json (three scales × three arms, full results and per-bud attribution), data/2026-12-17-deepdown-kernel-posthoc.py and data/2026-12-17-deepdown-kernel-posthoc.json (shares, gains, tolerance gaps and the P7 verdict recomputation).
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter . Detector detector/color_segmentation.py (lines 67–71, the morphology implementation behind the kernel-1 identity); simulator simulator/generate.py (bud radius sampled 11–17, blooms 30–50).
- OpenCV documentation: resize with INTER_AREA/INTER_LINEAR, morphologyEx, findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator, clutter planting and measurement scripts were written by the author, and the experiments ran on locally generated synthetic data. No client data, client images or identifying information are involved.
