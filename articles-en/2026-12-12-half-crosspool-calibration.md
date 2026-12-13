# Adding One Local Correction Frame Just Moves the Luck: Half-Cross-Pool Calibration, Measured — a Single Frame's Reference Scatter Exceeds the Pool Gap Itself

Author: Guangyi Zhao

## 1. Background

The 2026-11-29 article in this series landed on a hard conclusion: cross-pool calibration is a rigid shift of about ±6 points in an unknown direction — five of six applications got worse, one improved only because the direction happened to align — and its prescription was that calibration frames must come from the target pool itself, even if only one frame. That article's most concrete open question was its own candidate remedy, "half-cross-pool": start from a borrowed calibration, then add local correction frames from the target pool. Can that remove the directional luck of the shift?

Intuitively it should work: the borrowed frames give a roughly right reference, and the local frames measure the inter-pool shift so it can be subtracted. But the intuition hides an unmeasured premise — how accurate is a local correction frame's own reference? The R1 experiment of 2026-11-13 had already hinted at trouble: single-frame self-calibration is a lottery, and which of a pool's four frames you draw can move the reference by double-digit percentages. This round turns half-cross-pool into a proper experiment. The preregistration was frozen first (`data/2026-12-12-half-crosspool-prereg.md`): the half-cross reference is a log-space weighted blend of the borrowed reference and a k-frame local reference (borrowed pool weighted 4, each local frame weighted 1), for k = 1/2/3, compared in the same run against pure borrowing, pure local k frames, full self-calibration, and no calibration. The headline: half-cross-pool does not eliminate luck. It moves luck's source from the borrowed frames' direction to the local frames' draw — at k = 1 a single frame's reference scatter is larger than the inter-pool gap itself; as k grows most applications do converge, but the direction of convergence is still set by whichever frames happened to be drawn.

## 2. Method

Data and conventions are unchanged from 2026-11-29: the same two pools X1/X2 (seeds 21111–21414 and 22111–22414, four scenes each; generator truth matched nominal counts scene by scene — X1: 133 blooms and 76 buds, X2: 135 blooms and 76 buds), the same three estimators BLIND7/BLIND3/BLINDRAW with the same legacy references (3806.0/3740.0/3718.5), the same 15 scales, the main band being the 11 shared scales s ∈ [0.12, 0.8] excluding the s = 0.5 calibration scale, and the BAD line at |relative error| > 10%. Replication first: this round's full self-calibration references reproduce the published 2026-11-29 values digit for digit (X1: 3710.0/3612.0/3736.0; X2: 4170.0/4100.0/4192.0), so the pipeline has not drifted.

Local correction frames follow the frozen order: the target pool's first k scenes by ascending seed, using only their pooled s = 0.5 upper-cluster median to form the local reference OWN(k). The half-cross reference is SEMI(k) = exp((4·ln CROSS + k·ln OWN(k))/(4+k)), where CROSS is the other pool's full self-calibration reference. The 4-to-k weighting is a design choice, not a fitted result — it encodes the prior that the borrowed calibration aggregates four frames of information — which is exactly why the pure local arms OWN(k) are reported alongside, so readers can separate the blend's contribution from the local frames' own. Six applications (2 pools × 3 estimators) × nine arms, each scored by shared-band MAE, mean signed error (the residual shift), and BAD count. Six preregistered predictions (P1–P6) are settled in Section 4; anything that follows from a definition by algebra is treated as a check, not a prediction (the P3 lesson of 2026-11-29).

## 3. Measurements

### 3.1 The correction frames face their own test first: a single frame is a lottery ticket, and its scatter exceeds the pool gap

Start with the correction frames themselves. X1's local reference by k, for BLIND7: 4636.0 (k=1) / 3580.8 (k=2) / 3350.0 (k=3), against a full-pool value of 3710.0 — the single drawn frame sits 25.0% above the full reference, the first three frames pooled sit 9.7% below it, and only the fourth frame pulls the reference back. All three estimators share the shape: k=1 runs about 25% high (24.9–25.7%), k=3 runs 7–10% low. X2 is the mirror image: k=1 gives 3670.0/3636.0/3776.0, some 10–12% below the full values (4170.0/4100.0/4192.0); from k=2 the references are back within ±0.5% of full, and within ±1% at k=3.

Now compare that scatter with the quantity it is meant to correct: the inter-pool reference gap measured on 2026-11-29 was +12.2% to +13.5%. On the X1 side, a single correction frame's own error (+25%) is twice the pool gap. Using it to "correct" a borrowed reference means subtracting a smaller unknown with a larger one. Almost everything about half-cross-pool at k=1 follows from this one line.

### 3.2 k = 1: the shift shrinks in only half the applications

Residual shift (shared-band mean signed error), CROSS → SEMI(1): X1-BLIND7 +1.19% → +0.12% (smaller), X1-BLIND3 −7.85% → −8.78% (larger), X1-BLINDRAW −8.03% → −9.03% (larger), X2-BLIND7 +10.49% → +10.60% (larger), X2-BLIND3 +3.75% → +3.68% (smaller), X2-BLINDRAW +2.38% → +2.28% (smaller). Three smaller, three larger; P1, which bet on at least five of six shrinking, misses.

The mechanism is plain: the local frame carries weight 1/5 in the blend, so in log space it can move the shift by roughly one fifth of the local reference's deviation from the borrowed one. X1's single frame runs 25% high, and its relation to the borrowed direction differs per estimator: for BLIND7 the high local draw happens to cancel the small +1.19% residual shift left after borrowing, landing at +0.12%; for BLIND3 and BLINDRAW, whose borrowed shifts were already −7.85%/−8.03%, the high local draw — folded through the square-root relation of ŝ — pushes the shift about a point further out. Too small a correction, in a direction set by the draw: half-cross-pool at k=1 amounts to adding a small random perturbation on top of the original shift.

The pure local arm OWN(1) more directly falsifies the old "one frame beats borrowing" prescription: its shared-band MAE is worse than borrowing in three applications — X1-BLIND3 (12.43% vs 7.85%), X1-BLINDRAW (12.98% vs 8.03%), X2-BLIND7 (11.08% vs 10.49%) — and better in three, so P5's bet on at least four wins also misses. The second half of the 2026-11-29 prescription ("one frame, though unstable, is still better in magnitude than borrowing") does not survive this same-pool retest: it is sensitive to the frame draw, and this round both pools' first frames happened to be the frames furthest from their pools' full references (+25% for X1's first frame, −12% for X2's).

### 3.3 As k grows: most applications converge — with one counterexample

SEMI's shared-band MAE trajectory in k: X1-BLIND3 8.78% → 5.26% → 3.44%, X1-BLINDRAW 9.03% → 5.60% → 4.12%, X2-BLIND7 10.60% → 8.33% → 7.77%, X2-BLIND3 4.13% → 2.59% → 2.37%, X2-BLINDRAW 6.53% → 4.91% → 4.51% — five monotone descents; in those five, SEMI(3) lands within 1.5 points of full self-calibration (as close as 0.45 points for X2-BLIND3) and beats pure borrowing in all five. P2 (monotone in at least five of six) and P3 (within 1.5 points of full self-calibration in at least five of six) both hold.

The counterexample is X1-BLIND7: SEMI runs 5.09% → 6.27% → 7.01%, worsening with every added frame. Its SEMI(3) is within 0.71 points of full self-calibration, so it passes P3's letter — but the direction is "retreating from borrowed luck": Section 3.1 already showed X1's first three frames pool to a reference systematically below the full one (3350.0 vs 3710.0), so the more local weight the blend carries, the further the reference is dragged by those three frames — while borrowing, in this one application, had its direction aligned by chance (the single improving case of 2026-11-29). The counterexample's value is that it pins down what SEMI(k) converges to: not the truth, but the pool as represented by the frames actually drawn. If the local frames carry their own systematic bias (three frames low in the same direction), adding frames entrenches it. Convergence is not correctness; it only guarantees you are no longer ruled by borrowed luck, but by local composition instead.

The direction-luck ledger (P4): taking the sign of full self-calibration's signed error as the reference, CROSS flips sign in 2 of 6 applications — X2-BLIND3 and X2-BLINDRAW, whose self biases were −2.61%/−3.34%, are pushed positive to +3.75%/+2.38% by borrowing X1's reference; the borrowed frames rewrite the bias's direction. SEMI(3) leaves only one flip (X2-BLIND3 at +1.00%; X2-BLINDRAW is pulled back to −0.06%). Both halves of the preregistered bet land inside their bounds, so P4 holds — but with six applications this is directional evidence only.

### 3.4 Routine replication

At s = 1.0, BLINDRAW's error across the OLD/CROSS/SEMI(3)/OWN references in both pools — eight combinations — runs from −57.67% to −54.98%, all below the −40% line and digit-identical to the six-combination range of 2026-11-29: the fragmentation scale is reference-independent, for the fourth time (P6). Separately, all shared-band figures in this round were recomputed from the raw pooled upper medians; individual values differ from the published 2026-11-29 MAEs by at most 0.01 points of rounding (e.g., X1-BLIND3 cross-pool 7.85% here vs 7.86% published), which changes no conclusion.

## 4. Preregistration scorecard

- P1 (SEMI(1) residual shift smaller than CROSS in ≥5/6): missed. Three smaller, three larger (Section 3.2).
- P2 (SEMI MAE monotone non-increasing in k, ≥5/6): hit. Five monotone descents; the sole exception, X1-BLIND7, rises monotonically (Section 3.3).
- P3 (SEMI(3) within 1.5 points of full self-calibration MAE, ≥5/6): hit. The six gaps are 0.71/1.01/1.37/3.28/0.45/1.17 points; the only one over the line is X2-BLIND7, whose borrowed shift (+10.49%) is too large for a 3/7 local weight to pull back.
- P4 (CROSS flips sign ≥2 times, SEMI(3) ≤1): held. Measured 2 against 1; small sample, recorded as directional evidence.
- P5 (pure local OWN(1) MAE beats CROSS in ≥4/6): missed. Three wins, three losses (Section 3.2); the "one frame beats borrowing" prescription does not stand this round.
- P6 (s = 1.0 BLINDRAW below −40% in all eight combinations): hit. −57.67% to −54.98%.

## 5. Analysis and trade-offs

First, half-cross-pool's failure mode is not the blending formula; it is the correction frames' representativeness. That both pools' first frames were their pools' most deviant frames is not fully explained by chance — single-scene references simply scatter at the ±10–25% level (scene composition and seed-level systematic differences; see 2026-11-25), and any scheme that uses exactly one frame — pure local R1, or half-cross at k=1 — is betting on that scatter. The deployment prescription therefore changes: the threshold for correction frames is not "have one" but "have enough". In this round's data, k=2 is the first point where most applications begin to converge (X2's three estimators are back within ±0.5% of full at k=2; X1's k=2 still runs about −3.5%), and at k=3 five applications approach full self-calibration. If only one frame exists, it serves better as an alarm than as a corrector: if the local frame's reference differs from the borrowed one by more than roughly 10%, do not trust the borrowed reference at all.

Second, this round offers no better fixed weight than 4-to-k — only its failure boundaries. When the borrowed shift is very large (X2-BLIND7's +10.49%), a 3/7 local weight cannot pull within 1.5 points; when the local composition is itself biased (X1's first three frames), more local weight means being wrong more steadily. The weight should adapt to the measured gap between the borrowed and local references — the larger the gap, the more to trust the local side — but that is a design for the next round to preregister and test, not a conclusion to back-fit here.

Third, the luck was never eliminated; it changed accounts. The calibration problem of this whole line now compresses into one sentence: all of a reference's uncertainty lives in which frames define it — borrowed frames are someone else's frames, local frames are drawn frames, full self-calibration is all the frames — and every reduction in luck comes from frame count and composition coverage, not from formula cleverness. A formula can only avoid amplifying it.

## 6. Limitations and open questions

- Still only two pools and six applications; sign statistics like P4 rest on a small sample. Multi-pool borrowing and the distribution over multiple frame draws are unmeasured — in particular, whether "the first frame is the most deviant frame" appearing in both pools this round is sampling luck or a seed-order structure of the generator is not isolated.
- Local frames were taken as the first k by seed order — a frozen rule, not random sampling. The scatter of OWN(k) and SEMI(k) under a different frame order (say, three random draws) is unmeasured, and is the single most valuable cell to fill next round.
- The blend weight is fixed at 4-to-k; an adaptive weight (by the measured borrowed-vs-local reference gap) is untested.
- End-to-end deployment F1 is still unmeasured this round; the effect of MAE and shift on routing follows the earlier articles' conventions.
- The conclusions hold for this simulator's profile: single-frame scatter of ±10–25% is this generator's measured value, and real deployments may scatter differently. The structural conclusion — a correction frame's scatter sets half-cross-pool's floor — does not depend on that number.

## 7. References

- Preregistration: `data/2026-12-12-half-crosspool-prereg.md` (frozen before the run).
- Raw data: `data/2026-12-12-half-crosspool-bench.json`; post-hoc summary: `data/2026-12-12-half-crosspool-posthoc.json` and its script (shared-band MAE, residual shift, BAD counts, and the P1–P6 scorecard all recomputed from the pooled upper medians).
- Earlier in this series: 2026-11-29, "Borrowed Calibration Frames Borrow the Other Pool's Bias" (the cross-pool baseline, six applications, and the 12% inter-pool reference gap); 2026-11-13, "Four Calibration Frames Recover Ninety Percent of the Transfer Bias" (the R1 single-frame lottery); 2026-11-25 (bias lives in the scene, not the sample count).
- Detector and generator: the Bloom-Counter repository, `detector/color_segmentation.py` and `simulator/generate.py`.

---

Author: Guangyi Zhao. All experiments, data, and text in this article are the author's own clean-room work: the simulated scenes are synthesized by the author's own generator, and the detection and estimation code is from the author's own repository. No client information is involved.
