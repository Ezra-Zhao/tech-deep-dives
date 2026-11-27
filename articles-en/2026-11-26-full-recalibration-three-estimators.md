# Recalibrating All Three Votes Removed Nine-Tenths of the Bias — but RAW's Ledger Cannot Be Read as a Mean

Author: Guangyi Zhao

## 1. Problem and background

My 2026-11-13 installment did half a job. I gave one estimator, BLINDRAW, a fresh reference computed from calibration frames shot in the new pool, and recovered most of its transfer bias. But the other two votes inside the three-estimator median, MED3 — BLIND7 and BLIND3 — kept their old references (3806.0 and 3740.0), calibrated back on 2026-10-25 on the original scenes. The production MED3 was therefore a hybrid: one new vote, two old ones. And the 2026-11-13 per-scene data already hinted at the rest of the story: in the healthy band of both new pools, all three estimators leaned the same way, +3% to +7%. The bias was a property of the pool, not of one estimator.

This installment finishes the job. All three estimators get new references from the same pool calibration frames (the s=0.5 scale only, same scale and same reasoning as 2026-11-13), and I measure three things. First, does the shared healthy-band bias disappear wholesale? Second, how much does MED3 move — in 2026-11-13 I bet its net response would be small because the median vote usually is not the recalibrated one; with all three votes shifted at once, does that reasoning survive? Third, the shape of BLIND7's failure band: recalibration is mathematically a multiplicative shift, new error = (1 + old error) × sqrt(old reference / new reference) − 1. It can move an error curve up or down; it cannot change the curve's shape. If the failure band is manufactured by a cluster-splitting mechanism, a new reference can at most push it one scale earlier or later.

The headline: for the two morphology estimators (BLIND7, BLIND3), 87% to 98% of the healthy-band bias is recovered, cleanly, in both pools. RAW's healthy-band mean bias goes from −1.0% to −6.0%, which looks like calibration making things worse — but that is the mean lying. RAW does not have a flat error curve in the healthy band at all; Section 3.3 takes that ledger apart. And MED3's healthy-band MAE falls from about 4% to 0.6–0.7%, far more than I preregistered. The second half of P4 is mine to concede.

## 2. Method

The preregistration was frozen to disk before any numbers ran (data/2026-11-26-full-recalibration-prereg.md), including the analysis bands, the recovery definition, and predictions P1 to P6. Misses are conceded in the text, as usual in this series.

Estimators are unchanged from every installment since 2026-10-25: BLIND7 (kernel 7, old reference 3806.0), BLIND3 (kernel 3, old reference 3740.0), BLINDRAW (no morphology, connected-component pixel areas, old reference 3718.5), each a blind 2-means whose upper-cluster median is square-rooted into an ŝ. MED3 is the median of the three; the BAD line is 10%. RAW areas use connectedComponentsWithStats pixel counts, per the 2026-11-13 correction — not contourArea; that incident is documented in the older piece.

The new data are two new pools of four new scenes each, seeds never used in any earlier installment: U1 = 7111 (34,20), 7212 (30,17), 7313 (37,21), 7414 (32,18), 209 targets actually placed; U2 = 8111 (35,19), 8212 (31,18), 8313 (36,20), 8414 (33,19), 211 targets. Composition matches the standard scenes of earlier installments (nominal blooms, buds; placed counts are generator truth, and nothing was dropped this run).

Full recalibration, frozen in advance: each estimator's new reference FULL is its own upper-cluster median over the pooled s=0.5 frames of all four scenes, divided by 0.25 — same pool, same frames, each estimator calibrated on its own areas. The new references came out at U1: m7 4082.0, m3 4030.0, raw 4128.0; U2: m7 4124.0, m3 4028.0, raw 4140.0 — all three 7% to 11% above the old references in area terms, which is exactly where the old bias lived: the upper-cluster area statistic of this batch of scenes runs 7% to 11% above what the 2026-10-25 calibration scenes produced. The s=0.5 scale is a circular scale under FULL — the pooled ŝ there is 0.5 by construction (individual scenes need not read zero; every summary in this article is pooled) — and is excluded from every summary, for the old references too, to keep the comparison honest. Bands, defined before the run: healthy = 0.8, 0.65, 0.4, 0.35; failure = 0.30, 0.28, 0.25, 0.22; the low band (below 0.22) is descriptive only; s=1.0 is reported separately. Bias is the mean signed error over the healthy band; recovery = 1 − |new bias| / |old bias|.

## 3. Results

### 3.1 The healthy band: the morphology pair's bias is simply gone

| Pool | Estimator | Old bias | New bias | Recovery | Old MAE | New MAE |
|---|---|---|---|---|---|---|
| U1 | BLIND7 | +3.87% | +0.29% | 92.5% | 3.87% | 0.76% |
| U1 | BLIND3 | +3.90% | +0.09% | 97.7% | 3.90% | 0.78% |
| U1 | BLINDRAW | −0.99% | −6.02% | −508% | 9.01% | 6.15% |
| U2 | BLIND7 | +4.46% | +0.36% | 91.9% | 4.46% | 0.61% |
| U2 | BLIND3 | +4.38% | +0.58% | 86.8% | 4.38% | 0.83% |
| U2 | BLINDRAW | −0.96% | −6.13% | −539% | 9.02% | 6.13% |

BLIND7 and BLIND3 carry old biases of +3.9% to +4.5% in both pools, and the per-scale values are tidy (U1 BLIND7 across the healthy band: +4.84%, +4.48%, +3.12%, +3.03%) — a textbook pool-level shift. After full recalibration the four scales land between −0.74% and +1.22%, with 87% to 98% of the bias recovered. There is no mystery here: a multiplicative shift is the right medicine for a multiplicative bias. What is worth recording is that it held in two independent new pools, with residuals under 0.6 points.

### 3.2 MED3: in the healthy band, the median vote sits on a recalibrated ticket

MED3's healthy-band MAE falls from 3.88% to 0.67% in U1 and from 4.51% to 0.60% in U2; BAD points across all 30 pooled points are 0 under both reference sets. My 2026-11-13 reasoning — "MED3 barely responds, because the median identity is usually not RAW" — turns out to be band-dependent in a way I had backwards. In the failure band it holds (Section 3.4: the median identity is RAW at all eight failure-band points). In the healthy band it inverts: at most healthy points the median is BLIND7 or BLIND3, and RAW is the middle vote at exactly one of the eight (U2, s=0.4). Shift all three votes and the middle one is precisely one of the two votes that shift cleanest, so MED3's healthy-band error is recovered at nearly the full rate. The concrete lesson: any claim about MED3's sensitivity to recalibration has to be made per band, from the identity ledger. "Medians are robust" as a blanket sentence mixes two bands that behave oppositely.

### 3.3 RAW: a −1% mean is two ledgers cancelling, not an absence of bias

RAW's row is the one worth the article. Its old healthy-band bias, −0.99% and −0.96%, looks like the best of the three. Per scale it is a different animal: at s=0.8 both pools sit at about −20% (−19.99% and −19.96%), while the other three scales (0.65, 0.4, 0.35) run +5.1% to +5.5%. The −20% scale is the partial-fragmentation transition already recorded on 2026-11-13 — at s=0.8 petals begin to break up and fragments drag the upper median down. The +5% scales carry the same pool-level positive bias as the other two estimators. One −20 and three +5s cancel into a −1 mean. That is not "RAW is unbiased in the healthy band"; it is "RAW has two opposite-signed diseases in the healthy band."

RAW also receives the largest shift of the three (new references 4128.0 and 4140.0 against the old 3718.5, about −5.3% on ŝ). The outcome writes itself: the three +5% scales are calibrated to between −0.3% and +0.1%, beautifully; the s=0.8 scale is pushed from −20% to −24%, worse. The mean bias therefore degrades from −1% to −6% and the recovery formula returns a meaningless −508% — not a calibration failure, but a demonstration that recovery-of-the-mean is the wrong instrument for a non-flat curve. MAE, notably, improves from 9.0% to 6.1%: zeroing three scales saves more than deepening one costs. The deployable version of this finding: if you use RAW, its s≈0.8 fragmentation transition has to be handled on its own — avoid that distance band, or refuse RAW's vote there. Averaging it into a single calibration curve keeps the books tidy and keeps the disease.

### 3.4 The failure band: same shape, and the line is a matter of the pool

BLIND7's failure band, U1: old errors +16.7%, +18.3%, +17.7%, +17.3% become +12.7%, +14.2%, +13.6%, +13.3% — all four still BAD. U2: +10.5%, +12.6%, +12.0%, +14.4% become +6.2%, +8.2%, +7.6%, +9.9% — all four clear the line. Total BAD scales across both pools: 8 down to 4. The shape reading has to be separated from the line reading. The step is still there in both pools: U2's shifted failure band (+6.2% to +9.9%) remains a solid shelf above its ≈0% healthy band, and U1's sits unchanged in character at +13%. What disappeared in U2 is only the line-crossing, because that pool's failure magnitude happened to live within one shift of the 10% line. Recalibration did not cure cluster splitting; it carried the whole curve down about four points, and whether the curve then clears a fixed threshold depends on how far the pool's failure magnitude started from that threshold. In the failure band, MED3's identity is RAW at all eight points in both pools, and its error barely notices BLIND7's recalibration (about +5% shifted to about 0%, courtesy of RAW's own new reference).

### 3.5 Divergence: rewritten by the shift, but rewritten tidily

Each of the two morphology estimators is multiplied by its own constant, so their divergence translates by a computable amount. Across the eight main-band scales (healthy plus failure), the new-minus-old divergence difference is +0.22 to +0.31 points in U1 (range 0.09 points) and −0.27 to −0.35 points in U2 (range 0.08 points) — near-constant, as preregistered in P6. At a few tenths of a point it cannot flip healthy-band tiers wholesale (healthy divergence lives between −0.3% and +0.3% anyway), but anyone who sets a divergence threshold with sub-tenth-point precision owes this translation a line in their budget. At s=1.0: RAW reads −52.0% and −55.1% under the old reference, −54.5% and −57.4% under the new — fragmentation remains reference-independent. BLIND7's s=1.0 new-minus-old difference is 3.6 and 4.1 points, slightly above the 3-point cap I preregistered in P5; the shift itself is about four points, and the cap was my underestimate.

## 4. Analysis and trade-offs

The six preregistered predictions, scored as written:

- P1, half. I bet on "all three estimators same sign, each at least 1.5%." BLIND7 and BLIND3 comply in both pools (+3.9% to +4.5%, exceeded). RAW's mean is −1.0%, wrong sign and under the floor — but Section 3.3 shows its +5% component is the same shared bias, with the sign flipped by the s=0.8 fragmentation scale cancelling inside the mean. Literally not fully met; mechanically, the shared bias is present in all three.
- P2, missed as frozen. I bet on "at least 5 of 6 pool×estimator combinations improve, mean recovery at least 50%." The four morphology combinations pass with 87–98% recovery; both RAW combinations go backwards on the mean-bias instrument, for 4 of 6. My error was handing RAW the mean-bias ruler in the first place; written per-scale, this prediction could have been correct.
- P3, missed literally, mechanism intact. I bet the combined BAD count would stay at least 7 of 8; it fell to 4, because U2's failure magnitude sat within one shift of the line — the case I underweighted before the run. The step itself persists in both pools, so the shape conclusion of Section 3.4 stands.
- P4, half. "BAD count no worse" holds (0 against 0). "Healthy-band MAE difference under 0.5 points" misses: the improvement is 3.2 and 3.9 points. Good news, wrong prediction, recorded as such.
- P5, half. RAW at s=1.0 is below −40% under both reference sets, as bet. BLIND7's s=1.0 shift is 3.6 and 4.1 points against my 3-point cap.
- P6, full. The divergence translation is near-constant across the main band, ranges under 0.1 points in both pools.

Three conclusions for whoever deploys this class of pipeline. One, periodic recalibration pays for morphology pipelines: one pooled known-distance calibration frame (here, four scenes at s=0.5) pulls a +4%-class scene-transfer bias back under 0.6 points, reproduced in two independent pools. Two, MED3 does not get to skip recalibration on "medians are robust" grounds — its healthy-band identity sits on the morphology votes, so the calibration benefit passes through almost in full. Three, RAW's job description changes: its value is being MED3's middle vote in the failure band, where it is the most stable of the three; its hazards are the s≈0.8 fragmentation transition and the s=1.0 fragmentation band, and neither is fixable by calibration — only by per-band rules about which votes to trust.

## 5. Limitations and open questions

First, the calibration frames come from the same pools as the evaluation (different scales, same scenes). That simulates "arrive on site, shoot one known-distance frame, then work" — not zero-shot transfer to an unseen site; cross-pool calibration is a separate item in the topic pool (No. 25) and this run does not borrow its conclusions. Second, the healthy band has four scales and there are two pools; I have not run an uncertainty analysis that could rank the recovery figures (87% versus 98%), so I report them as a range, not a league table. Third, the width of RAW's s=0.8 fragmentation transition is unmeasured: −20% is what one scale reads; how the transition behaves at 0.9 and 0.7, and how it moves with scene composition, deserves its own item. Fourth, calibration here uses a single scale, s=0.5; whether multi-scale calibration cross-checks can catch a corrupted calibration frame is topic-pool item No. 23 — this run's calibration frames happened to be healthy in both pools and offer no counterexample. Fifth, everything here is a statement about this simulator's profile: real field flowers have wider area distributions and larger between-plot center differences, so transfer bias could plausibly be more common in the field, not less; whether the recalibration benefit survives there is a field question this simulator cannot answer, and the magnitudes certainly do not transfer.

## 6. References

- Preregistration for this run: data/2026-11-26-full-recalibration-prereg.md (frozen before the run; bands, recovery definition, P1–P6).
- Raw data for this run: data/2026-11-26-full-recalibration-bench.json (15 pooled scales per pool, old and new errors for all three estimators, MED3 identities, divergences); summary: data/2026-11-26-full-recalibration-posthoc.json; bench: data/2026-11-26-full-recalibration-bench.py and data/2026-11-26-full-recalibration-posthoc.py.
- Predecessors: 2026-11-13, "Four Calibration Frames Recover Nine-Tenths of the Transfer Bias" (RAW-only recalibration, the R4 definition, the s=1.0 anchor incident); 2026-11-05, "Take the Median of Three Votes" (MED3's definition and identity ledger); 2026-10-25, "Can You Trust an Estimated s?" (the original calibration of references 3806.0, 3740.0, 3718.5).
- Simulator and detector source: the Bloom-Counter repository, simulator/generate.py and detector/color_segmentation.py.

---

Author: Guangyi Zhao. The experiment design, bench code, and data in this article are the author's own clean-room work, produced with a self-built simulator; no client data or third-party restricted material is involved.
