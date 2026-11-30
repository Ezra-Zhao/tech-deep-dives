# A Borrowed Calibration Frame Borrows the Other Pool's Bias: Cross-Pool Calibration Transfer, Measured — a 12% Reference Gap Decided by One Rigid Shift

Author: Guangyi Zhao
Date: 2026-11-29

## 1. Problem and background

Recalibration has a good record in this series: on 2026-11-13, four calibration frames from the same pool recovered about 90% of the transfer bias, and on 2026-11-26 a full three-estimator recalibration removed about 90% of the healthy-band bias. But those experiments shared one tidy premise — the calibration frames and the images being calibrated came from the same pool, the same batch of scenes, the same "site." Real deployments are rarely that tidy: often the only calibration frame at hand was shot in another pool (another batch of scenes, another device, the previous site). Can it set the reference for a new pool?

The topic pool asked it concretely: take pool A's calibration frame to set pool B's reference — is B's bias replaced by A's bias, or partially cancelled? This round froze a pre-registration (`data/2026-11-29-crosspool-calibration-prereg.md`) before running anything: two brand-new pools, three estimators, and a three-way comparison of the old reference, the own-pool reference, and the cross-pool reference. The short answer: cross-pool calibration produces no cancellation magic. It is a deterministic shift fixed by the ratio of the two pools' references — this time about 5.7–6.4 points large. Where you land after the shift depends on whether the target pool's own bias happens to point the other way. Of six cross-pool applications, five were worse than own-pool calibration and only one improved, by directional luck; against doing nothing (the old reference), only two of six were better. A borrowed calibration frame mostly borrows the other pool's bias.

## 2. Method

The series' definitions are unchanged: BLIND7 (kernel 7, old reference 3806.0), BLIND3 (kernel 3, old reference 3740.0), BLINDRAW (no morphology, connected-component pixel areas, old reference 3718.5), each estimating ŝ from the blind 2-means upper-cluster median; MED3 is the median of the three ŝ values; an absolute relative error above 10% is BAD. Scales are the usual 15 (1.0 down to 0.07); the main band is s∈[0.12, 0.8] (12 scales), and the adjudicating band is the 11 common scales excluding s=0.5 — the own-pool reference is exact at 0.5 by construction, while the cross-pool and old references have no such circularity there, so excluding it puts all three on the same footing.

New data: two new pools X1/X2, four previously unused seed scenes each (21111–21414, 22111–22414, verified by full-text search), with generator truth matching the nominal counts field by field — X1 has 133 blooms and 76 buds, X2 has 135 blooms and 76 buds.

The calibration rule was frozen in advance: each pool's own reference OWN is its pooled s=0.5 upper-cluster median divided by 0.25; the cross reference CROSS is the other pool's reference computed the same way, per estimator. Six pre-registered predictions (P1–P6) are settled in Section 4.

## 3. Measurements

### 3.1 The two pools' references differ by 12% to begin with

Own references: X1 is 3710.0 (BLIND7) / 3612.0 (BLIND3) / 3736.0 (RAW); X2 is 4170.0 / 4100.0 / 4192.0 — relative gaps of +12.4% / +13.5% / +12.2% (X1 as base). This is not calibration noise: each pool's calibration frame pools 209/211 contours, so the upper median itself is stable. What differs is the pools' systematic bias: X2's batch of scenes simply has flowers about an eighth "larger" (in area terms) at s=0.5 than X1's. This is the 2026-11-25 conclusion reappearing at the reference layer: the bias lives on the scenes (the pool), and sample size does not wash it out.

Converted into ŝ, the reference gap is a shift factor: X1 borrowing X2's reference multiplies every ŝ by about sqrt(3710/4170)≈0.943 — a downward shift of roughly 5.7–6.4 points; X2 borrowing X1's shifts everything up by about 6.0–6.5 points. The entire effect of cross-pool calibration is that one shift — Section 3.3 verifies this to the last digit.

### 3.2 Six cross-pool applications: five worse, one lucky direction

Common-band (11 scales) MAE, own → cross: X1's BLIND7 went 7.72% → 5.43% (better — the only one), BLIND3 2.43% → 7.86%, RAW 2.74% → 8.03%; X2's BLIND7 went 4.49% → 10.48% (common-band BAD rising from 0 to 7), BLIND3 2.83% → 4.20%, RAW 3.34% → 6.62%. Five worse, one better: P2 holds.

The single improvement, X1-BLIND7, is not evidence of a cancellation mechanism; it is evidence of the shift mechanism. X1's BLIND7 own bias was +7.28% (common band, the largest positive bias in the round), and the borrowed reference shifted it down by about 6.1 points, landing at +1.19% — pure directional luck. Concluding "cross-pool works" from that one application would be the same lottery error as reporting "s=0.8 is fine" from a single pool in the 2026-11-28 round.

Against the old reference (no calibration) it looks worse still: only two of the six cross-pool applications beat the old reference's common-band MAE (X1-BLIND7, 5.43% vs 6.96%; X2-RAW, 6.62% vs 6.83%, by a hair), and the other four were worse than doing nothing. The residual value of cross-pool calibration is not as general as expected: P4 missed.

### 3.3 "Replacement" is an algebraic identity, not an experimental finding

Pre-registered P3 bet that the cross-pool bias would match the "replacement-predicted bias" derived from the reference ratio (within 1.5 points). All six differences came out at exactly 0.0 points, with a maximum per-scale identity deviation of 0.0001 (rounding). This must be stated plainly: that hit carries no information. ŝ enters only through the reference, so swapping the reference necessarily multiplies every ŝ by a constant independent of s — the cross-pool error curve is necessarily a rigid shift of the own-pool curve. That is a definition, not a discovery. The round's real empirical content is only two things: how large the shift is (Section 3.1: about 6 points, from a 12% inter-pool reference gap), and which side of the BAD line the shift lands on (Section 3.2: mostly the worse side). Writing an identity into a pre-registration and then claiming the hit is a design lesson from this round, recorded in Section 5.

### 3.4 MED3 buffered the count, not the magnitude

Cross-pool MED3 had zero BAD points across all scales in both pools, no more than any single estimator's cross-pool BAD count (X2-BLIND7 had 7; X1-BLIND3 and RAW had 1 each), so P5 holds literally. But there is no buffering in magnitude: cross-pool MED3 common-band MAE was 5.79% (X1) and 5.20% (X2), against own-pool values of 0.62% / 0.90%. When all three votes are shifted by the same reference ratio, median voting is, as usual, powerless against a common-mode shift (consistent with the 2026-11-05 common-mode result); what it preserves is only the count of "did not cross the 10% line," while the estimates themselves are off by more than five points.

Two routine replications: at s=1.0, RAW under all three references in both pools (six combinations) erred by −54.98% to −57.67%, all below the −40% line — the fragmentation scale is reference-independent once again (P6). And at s=0.8, RAW was BAD under every reference in both pools (−23.10% to −29.46%), consistent with the fragmentation ebb tail of 2026-11-28; no reference swap rescues fragmentation.

## 4. Pre-registration scorecard

- P1 (own references of the two pools differ by ≥1% for at least two estimators): full hit, far past the line — +12.4% / +13.5% / +12.2% across the three estimators.
- P2 (at least four of six cross-pool applications have higher MAE than own-pool): full hit. Five worse, one better (directional luck, Section 3.2).
- P3 (replacement-prediction gap ≤1.5 points, at least four times): literal full hit, no information. All six gaps are 0.0; it is an algebraic identity (Section 3.3) and is not counted as an experimental hit.
- P4 (at least three cross-pool applications beat the old reference): missed. Only two, one of them by a 0.21-point hair.
- P5 (cross-pool MED3 BAD no more than any single estimator's): literal hit. The BAD count holds, but the MAE is unbuffered (Section 3.4); the conclusion must be read together with the magnitude.
- P6 (s=1.0 RAW still below −40% under all three references): full hit. Six combinations, −54.98% to −57.67%.

## 5. Analysis and trade-offs

First, the problem with cross-pool calibration is not the method; it is the size of the inter-pool bias. On this bench, pools differ by about 12% in reference terms — about a 6-point rigid shift in ŝ — which is larger than most within-pool residual biases after own-pool calibration (common-band MAE mostly 2–4%). Until the inter-pool bias itself is reduced, borrowing any pool's calibration frame trades your bias for theirs, plus a layer of luck. The deployment prescription is therefore hard: calibration frames must come from the target pool itself, even if there is only one (the 2026-11-13 R1 result suggests one frame, while unstable, still beats a borrowed frame in magnitude); and when no target-pool frame exists, using the old reference uncalibrated beat borrowing in four of this round's six cases.

Second, the measurements rewrite the "replacement or cancellation" question itself. Replacement is necessary at the identity level (a shift); cancellation is just the after-the-fact description of a shift whose direction happens to oppose the target pool's bias — and it is unpredictable, because at the moment you borrow the frame you do not know the target pool's own bias direction (if you did, you would not need to borrow). For practitioners, the expected effect of cross-pool calibration should therefore be assessed as "introducing a shift of about ±6 points in an unknown direction," not as "perhaps it cancels."

Third, pre-registrations must avoid identity predictions. A prediction like P3, which follows directly from the definitions, provides no evidence when it hits, yet it makes the scorecard look better. From the next round on, every prediction must first pass the test "could the measurement conceivably refute it?" — anything that cannot be refuted belongs in the methods section as a check, not in the prediction list.

The most concrete open question: what makes up the 12% inter-pool reference gap — scene composition (the flower-size distribution) or a systematic seed-level difference in the generator? This round did not decompose it. If the composition is observable (for instance, by measuring one frame of the target pool with the marker method of 2026-11-06), a "half-cross" scheme — a borrowed frame plus one local correction frame — might be viable; that is a candidate topic for a later round.

## 6. Limitations and open questions

- The conclusions hold for this simulator's profile: the 12% inter-pool reference gap is the measured value for two batches of seeds in this generator, and real multi-site deployments may see larger or smaller gaps. The structural conclusion — cross-pool equals a rigid shift whose payoff depends on directional luck — does not depend on that number.
- This round has only two pools and one mutual borrowing; the directional-luck statistics (five worse, one better) rest on a small sample. The distribution over many pools borrowing from each other was not measured.
- The composition of the inter-pool reference gap was not decomposed: how much is scene composition, size distribution, or a seed-level systematic difference is unknown.
- P3 was an identity prediction — a pre-registration design lesson, owned in the text (Sections 3.3 and 5).
- No end-to-end deployment F1 was measured this round; the effect of the MAE shift on routing and deployment choices was not tested.

## 7. References

- Pre-registration: `data/2026-11-29-crosspool-calibration-prereg.md` (frozen before the run).
- Raw data: `data/2026-11-29-crosspool-calibration-bench.json`; post-hoc summary: `data/2026-11-29-crosspool-calibration-posthoc.json` and the script of the same name (cross-pool errors recomputed from the pooled upper-cluster medians and the cross-pool references).
- Prior work in this series: 2026-11-13, "Four Calibration Frames Recover Nine-Tenths of the Transfer Bias" (the own-pool recalibration baseline and the one-frame R1 result); 2026-11-26, full three-estimator recalibration; 2026-11-25, per-scene calibration and sample size (the bias lives on the scenes); 2026-11-05, median voting and the common mode; 2026-11-28, the count-guard round (the single-pool lottery lesson).
- Detector and generator: the Bloom-Counter repository, `detector/color_segmentation.py` and `simulator/generate.py`.

---

Author: Guangyi Zhao. The experiments, data, and text in this article are the author's own clean-room work: the simulated scenes are synthesized by the author's own generator, and the detection and estimation code is from the author's own repository. No client information is involved.
