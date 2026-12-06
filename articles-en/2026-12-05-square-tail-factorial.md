# The Tail Was Not Blown Up by the Kernel: A 2×2 Factorial Isolation of Square-Tail Widening at Zoom-Out

Author: Guangyi Zhao
Date: 2026-12-05

## 1. Problem and Background

My 2026-11-19 article measured something odd: r=6 square clutter items that all sit at a normalised contour area of exactly 109.0 in the original image keep a falling median as the image shrinks (77.8 at s=0.3), yet their maximum climbs past the baseline — 121.9 at s=0.8, and at s=0.5 five squares land exactly on the floor line and leak through. The widening starts from zero and grows only a tail, never lifting the median. That article also left an explicit open question: the mechanism was never isolated. Two candidate factors — the block-averaging jitter of INTER_AREA resampling, and the weakening of morphological cleanup as the kernel shrinks with s (7→5→3) — were never separated.

This article splits them orthogonally in a 2×2 factorial. The result is more extreme than I preregistered: at every scale where the factorial decomposition is defined (s=0.8 and 0.65), the widening — identical verdicts under range, IQR and standard deviation — is one hundred percent resampling, and the kernel's share is zero. Not "the kernel is the minor factor": the kernel has no entry in the widening ledger at all. What the kernel does lives in two other ledgers. One is translation: fix the kernel back to 7 at s=0.65 and all 16 squares drop by exactly 14.2 each, the distribution's shape untouched. The other is extinction: at s≤0.4 a fixed kernel of 7 kills every square and circle, and at s=0.5 it kills all 16 circles first and then 11 of 16 resampled squares. And switching resampling off (the native-drawing arm) zeroes the widening at every scale — but the risk returns wearing a different face: at s=0.5 the native squares, their side rounded 5.5→6, sit as a whole batch exactly on the 120.0 floor line. The jitter is gone; systematic line-sitting arrives in its place.

The design was frozen before the run (data/2026-12-05-square-tail-factorial-prereg.md), with six preregistered predictions reconciled at the end: three fully correct, two half correct, and one that came true in a more extreme form than stated.

## 2. Method

The objects are verbatim from 2026-11-19: all r=6 clutter in the planting plan of the original 4 scenes (seeds 101/202/303/404) — 16 squares (side int(round(6·√π))=11, nominal area 121) and 16 circles (radius 6, nominal area ≈113.1), same RNG (90000+seed), same plan, same placement rules. The s grid {1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.22} is unchanged.

Four arms, each measuring the centre-containing contour's normalised area area/(s²) for all 32 r=6 targets at every scale, with no centre-containing contour recorded as missing:

- A — resampled × scaled kernel: the planted image downscaled whole with INTER_AREA (the 2026-11-19 route), kernel odd(7s) (7 at s=1.0/0.8, 5 at 0.65/0.5, 3 at 0.4 and below). The replication arm.
- B — resampled × fixed kernel: same images as A, kernel held at 7. A−B isolates the kernel-scaling effect under resampling.
- C — native × scaled kernel: the clean scene is downscaled first, then the r=6 squares/circles are drawn natively on the small frame at scaled geometry (centre round(cx·s), square side round(11·s), circle radius round(6·s), colours per item as planted), kernel odd(7s). A−C isolates resampling under the scaled kernel.
- D — native × fixed kernel: same images as C, kernel held at 7. The both-off control.

The widening measures were fixed before running: per arm and scale, n/found/missing, min/median/max, range, IQR, standard deviation, count ≥120, and count with raw area at or above the m=0 effective floor (the line-crossing count, same accounting as the 2026-11-19 leakage reconciliation). The factorial decomposition uses range and IQR as primary ledgers: resampling main effect = mean(range_A, range_B) − mean(range_C, range_D); kernel-scaling main effect = mean(range_A, range_C) − mean(range_B, range_D); shares normalised by the two main effects' absolute sum, reported per scale. A paired account (per-item area differences A−C and A−B) guards against distributional summaries hiding individual jumps. Where a fixed-kernel arm goes fully extinct (missing=16), that scale's range decomposition is undefined by preregistered rule — extinction itself is reported, no share is forced.

One structural fact disclosed up front: a native square is an axis-aligned, integer-pixel rectangle, and integer translation does not change its rasterisation — part of the native arm's zero range is a consequence of the construction (the position-phase degree of freedom is swallowed by integer drawing). This does not weaken the direction of the conclusion (the resampled arm's widening is precisely a product of sub-pixel phase), but the native "zero" should be read as "no phase freedom under integer rasterisation", not as a promise about every native renderer; see the limitations.

## 3. Measurements

### 3.1 Replication anchor: arm A matches 2026-11-19 item for item

Seven checks against published values all match exactly: square medians 109.0@1.0, 86.0@0.5, 77.8@0.3; maximum 121.9@0.8; line-crossing counts 1@0.8, 5@0.5, 1@0.4. The bench has not drifted, and the factorial arms can be spliced onto the old accounts. There is also a free internal control: at s=1.0 and 0.8 the scaled kernel is 7 anyway, so the arms coincide pairwise there — and indeed A equals B and C equals D exactly at those two scales. The instrument proves it has no cross-talk before it measures anything.

### 3.2 The widening table: the native arm is zero at every scale

Range (max−min) of r=6 square normalised area, four arms × seven scales:

| s | A resamp × scaled | B resamp × fixed 7 | C native × scaled | D native × fixed 7 |
|---|---|---|---|---|
| 1.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 0.8 | 40.6 | 40.6 | 0.0 | 0.0 |
| 0.65 | 33.1 | 33.1 | 0.0 | 0.0 |
| 0.5 | 64.0 | 0.0 (5 alive) | 0.0 | 0.0 |
| 0.4 | 56.2 | extinct 16/16 | 0.0 | extinct 16/16 |
| 0.3 | 88.9 | extinct 16/16 | 0.0 | extinct 16/16 |
| 0.22 | 41.3 (missing 5) | extinct 16/16 | 0.0 | extinct 16/16 |

IQR and standard deviation tell the same story: arm A's standard deviation runs 8.64/11.53/21.0/16.72/22.64 at s=0.8/0.65/0.5/0.4/0.3, and both native arms are 0.00 at every scale. Switching resampling off does not shrink the widening — it deletes it. The 16 native squares collapse to a single value per scale (107.8@0.8, 101.8@0.65, 87.5@0.4, 77.8@0.3, 41.3@0.22), and that value equals arm A's median exactly at five scales: the native arm returns the centre of the resampled distribution, and the jitter only spreads mass around that centre. The one exception is s=0.5 — native 120.0 against A's median 86.0 — which is a rounding step, not jitter (section 3.5).

The paired account agrees: per-item A−C differences average 4.3/8.3/27.8/12.3/13.2 in absolute value at s=0.8/0.65/0.5/0.4/0.3, with a maximum single-item jump of 64.0 (at s=0.5). Resampling moves individual squares by as much as the whole distributional spread — the widening is not propped up by a few outliers; every square gets its phase dice re-rolled.

### 3.3 Factorial decomposition: where defined, the kernel's share is zero

The preregistered decomposition at the scales where all four arms have survivors (1.0, 0.8, 0.65): at s=0.8, the resampling main effect on range is 40.6, the kernel main effect 0.0, interaction 0.0 — shares 100%/0%, and the standard-deviation ledger agrees. At s=0.65 the resampling main effects on range/IQR/std are 33.1/16.6/11.5 and the kernel main effects are all 0.0 — again 100%/0%. At s=1.0 there is no widening anywhere and nothing to decompose.

From s=0.5 the decomposition is polluted by extinction, and by preregistered rule I do not force a share: arm B has only 5 survivors there, all coincidentally equal (96.0), so its range of 0 means "11 killed, survivors happen to agree", not "no widening" — feeding that cell into the formula would manufacture a fake 50%/50% split (the posthoc file records that degenerate value, flagged unreadable). The correct reading is layered: whether widening exists is decided by resampling (wherever resampling is present and the target survives, the full widening is there); the kernel decides whether the target survives at all, and where the survivors sit. Those two kernel ledgers are next.

### 3.4 The kernel's two ledgers: translation and extinction — never widening

The translation ledger is fully visible only at s=0.65 (deeper, it hands over to extinction): kernel 7 instead of 5 lowers every single square's normalised area by exactly 14.2 — the paired difference is 14.2 for all 16 items, mean and maximum absolute difference identical — median 101.8→87.6, maximum 118.3→104.1, range, IQR and standard deviation bit-identical. The kernel acts here as a rigid translation operator: it presses the whole distribution down (the net of closing's corner-filling gain against opening's erosion), and it does not touch who is bigger than whom. The native arm reproduces the same translation at the same scale (C−D paired difference also exactly 14.2 per item): the shift depends only on the kernel-size difference, not on the image source.

The extinction ledger advances with s. At s=0.5 the fixed kernel kills circles first — 16/16 in both arms B and D, while circles fully survive under the scaled kernel in both image sources. Squares split: resampled squares lose 11/16 (the 5 survivors coincide at 96.0), native squares survive 16/16 but translated to 96.0 — under the same kernel 7, a native square's crisp edges and solid mask withstand the opening, while a resampled square's block-averaged grey fringe makes its effective mask thinner, so it dies first. At s≤0.4 the fixed kernel extinguishes everything — squares and circles, native and resampled, 64 of 64 targets missing per scale. This cross-checks the morphological-loss story of the 2026-12-04 deep-scale article: kernel 7 is simply the extinction line for r=6-sized targets at s≤0.4, and the scaled kernel (3) is the only reason this pipeline stays alive at depth — but its merit is in the survival ledger, not the widening ledger.

A footnote: arm A itself loses 5 squares at s=0.22 (and 11 circles go missing there in arm A) — deep-scale survival trouble is not exclusive to the fixed kernel, only one grade worse there.

### 3.5 After the jitter is gone: at s=0.5 the native squares sit on the line as a batch

The native route is not free safety. At s=0.5 the native square side is round(11×0.5)=round(5.5)=6 (Python's banker's rounding to even), 9% above the geometric truth of 5.5; all 16 native squares land at a normalised area of exactly 120.0, and their line-crossing count against the m=0 effective floor (raw 30) is 16/16 — where arm A has only 5 crossings and a median of 86.0. In other words: resampling spreads the risk into a tail (a few individuals pushed over the line by phase), while native integer drawing concentrates it into a step (round the wrong way and the entire batch sits on the line at once). The two risks demand opposite handling: a tail is priced with an upper-quantile margin (the 2026-11-19 conclusion); a step is audited in the rounding rule itself — round versus floor at s=0.5 is the difference between 16 crossings and 0 (the floor figure, a normalised ≈83 at side 5, is a geometric estimate only, flagged as such; no floor arm was run).

At every other scale the native value equals arm A's median exactly (section 3.2), so the s=0.5 step is a local phenomenon of 5.5 being a half-integer, not a systematic native overestimate — and precisely because it fires at exactly one scale in a sweep, it is harder to guard against than a systematic bias would be.

### 3.6 Circle controls: weaker widening, not immunity

Arm A circle ranges run 0/32.0/20.1/34.0/62.5/33.3/41.3 (s from 1.0 to 0.22) against the squares' 0/40.6/33.1/64.0/56.2/88.9/41.3: smaller at four scales (0.8/0.65/0.5/0.3), larger at s=0.4 (62.5 vs 56.2), tied at 1.0 and 0.22. The circle count ≥120 is zero in every arm at every scale, matching the prior: with no corners, block-averaging phase jitter is largely absorbed by the smooth contour and the tail never reaches the floor line. But the s=0.4 reversal is a reminder that circle widening is not a fixed fraction of square widening — it is the same phase dice with fewer faces. Native circles also collapse to a single value per scale (90.6@0.8, 85.2@0.65, 72.0@0.5, 50.0@0.4, 88.9@0.3, 41.3@0.22): resampling is the sole source of circle widening too.

### 3.7 Preregistration reconciliation

P1 (replication) fully correct: all seven checks match exactly (section 3.1). P2 (native range at most half of A's) fully correct and far exceeded: both native arms are at zero at every scale, not half. P3 (kernel a secondary, same-direction factor) half correct: B's maximum and crossing count never exceed A's (104.1 vs 118.3 at 0.65; survivors at 96.0 with 0 crossings vs 5 at s=0.5; identical at 0.8 where the kernels coincide) — but the clause "B's range at s=0.5 remains at least half of A's" fails: B's range there is 0, not because the widening was tamed but because 11/16 were killed and the survivors coincide; the extinction ledger cut the widening ledger off, a mechanism my preregistration left no room for. P4 (shares) fully correct and more extreme: at the decomposable scales the resampling share is 100% and the kernel's 0%, beyond the predicted ≥60%/≤40%; the degenerate s=0.5 split (50%/50%) is disclosed as a pollution sample, not counted. P5 (circles) half correct: zero circles ≥120 anywhere, as predicted; but "circle range below square range at every scale" fails — circles exceed squares at s=0.4 (62.5 vs 56.2) and tie at two scales; what holds is smaller at four of seven. P6 (fixed-kernel cost) fully correct and far exceeded: circles fully extinct at s=0.5, squares and circles fully extinct at s≤0.4 — the median-collapse clause never even gets to apply, because at depth the fixed kernel does not injure the class, it deletes it.

## 4. Analysis and Trade-offs

First, the widening attribution is now closed: the sub-pixel phase jitter of INTER_AREA resampling is the sole source of the square (and circle) tail widening, and kernel scaling's share of it is zero. The either/or left open in 2026-11-19 is decided outright. From here on, "tail widening" in this line means: each target's dice are re-rolled by its phase against the downscale grid, with no morphological involvement. There are exactly two defences — price the tail with an upper-quantile margin (accept the jitter, charge for the tail), or remove the jittering step (native rendering, or the upscale-back U route) — and tuning the kernel is not among them.

Second, the scaled kernel's real job description is survival and translation, not shape. At s=0.65 it buys tail position with a 14.2 rigid shift; at s≤0.5 it buys the pipeline's continued existence by not extinguishing everything. The fixed kernel's tail-shortening at 0.65 (maximum 118.3→104.1) is a by-product of translation, paid for with extinction one grade deeper. That bounds any "tune the kernel to trim the tail" prescription: it is usable only in the shallow band where the kernel has not yet reached the survival line (exactly one scale in this bench, 0.65), and its effect must be read as translation — it also presses down the true targets' area readings, so the bud side of the account has to be recomputed in step; a prescription drawn from the clutter tail alone would be one-sided.

Third, the native route trades a statistical tail for a rounding step, and the s=0.5 batch crossing (16/16) is this round's most portable deployment warning: any pipeline that draws or annotates natively on a small frame and then measures (synthetic-data augmentation, simulation-to-measurement bridges, on-device low-resolution preprocessing) must audit its size-rounding rule scale by scale, especially where the scaled size lands on a half-integer. The audit is cheap and already demonstrated here: line the native value up against the resampled median per scale; the scale where they diverge is where the step lives.

Fourth, a methodological rule: when a factor can kill, a factorial decomposition must split the survival layer before the shape layer. Forcing the s=0.5 numbers through the decomposition formula yields a plausible-looking 50/50 split that is pure artefact. The handling used here — extinct scales are not decomposed, only reported as extinction — should be the standing rule for factorial measurements in this line: range, IQR and standard deviation are survivors-only quantities, and comparing distributions over different survivor sets is invalid before it is anything else.

## 5. Limitations and Open Questions

- The native arm's zero range is partly by construction: the integer rasterisation of an axis-aligned equal-sided square is invariant under integer translation, so the native arm switches off both the phase freedom and any sub-pixel rendering freedom. Whether a native route with rotation or anti-aliased sub-pixel drawing also shows zero widening is unmeasured.
- The native arm draws only the r=6 targets themselves onto a resampled clean background, so the boundary interaction (in the resampled arm, a square's edge pixels are block-averaged together with the background) does not exist natively. This round isolates "the target's own resampling jitter"; the boundary-mixing share is not separately split. The A−C paired differences are the same size as A's widening, which suggests boundary mixing is at most second-order — that is an inference, not a measurement.
- Factorial shares are strictly established only at s∈{0.8, 0.65} (deeper scales are truncated by fixed-kernel extinction). The "kernel share is zero" verdict rests on those two scales plus the qualitative translation/extinction ledgers; at deep scales the kernel's direct share of widening is unmeasurable because of extinction — but arm A's widening persists at full amplitude there (88.9 at s=0.3) while the native arm is zero, so resampling as the main cause stands at depth on the A−C contrast alone, without the four-arm decomposition.
- Only the round rule was measured for the s=0.5 native step; the step positions and crossing counts for floor/ceil rules are unmeasured (the floor number quoted is a geometric estimate, flagged). A full sweep of rounding rules as a deployment parameter is already a separate pool item (pool #32).
- All numbers remain this simulator's and this pipeline's (INTER_AREA, colour segmentation, kernel floor of 3): the 100%/0% shares, the 14.2 translation and the s=0.5 step position do not transfer directly to real photographs or other resampling algorithms (bilinear, Lanczos). What transfers is the factorial method, the survival-before-shape decomposition rule, and the attribution frame "ask resampling about widening, ask the kernel about survival".

## 6. References

- Prior work in this repo: "The Floor Went Up 40% and Zooming Out Ate a Third of the Buds" (2026-11-19; section 3.4's square-tail widening, this article's topic source, rules and planting identical), "The Floor Went Up 40% and Not One Bud Was Hurt" (2026-11-08; in-situ r=6 square contour priors), "The Band Does Not Narrow Smoothly — It Widens Once, Then Vanishes" (2026-12-04; deep-scale morphological loss and quantisation, cross-checked here).
- Preregistration, bench script and raw data: this project's data/2026-12-05-square-tail-factorial-prereg.md (frozen before the run, with the four-arm definitions and decomposition rules), data/2026-12-05-square-tail-factorial-bench.py, data/2026-12-05-square-tail-factorial-bench.json (per-item areas for four arms × seven scales × squares/circles), data/2026-12-05-square-tail-factorial-posthoc.py and data/2026-12-05-square-tail-factorial-posthoc.json (replication check, factorial decomposition, paired differences, circle controls).
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter . Detector: detector/color_segmentation.py; simulator: simulator/generate.py.
- OpenCV documentation: resize and INTER_AREA, morphologyEx, findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator, clutter planting and measurement scripts were written by the author, and the experiments were run on locally generated synthetic data. No client data, client images or identifiable information are involved.
