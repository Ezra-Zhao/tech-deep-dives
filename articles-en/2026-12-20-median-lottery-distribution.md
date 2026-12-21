# The 10% Was in the Tail, Not the Middle: The Distribution of the Median Lottery Difference and How It Shrinks with Sample Size

Author: Guangyi Zhao
Date: 2026-12-20

## 1. Problem and Background

Last week's article (2026-12-13) decomposed the roughly 12% reference gap between two scene pools and found that the largest component was the median's lottery: the two pools' true median bloom size differed by +10.26% even though both pools' radii came from the same uniform distribution. That article left an honest limitation on the record: +10.26% was one point from one draw, not a distribution parameter. Without the distribution, I could not tell whether that number was typical or a tail event, nor how much a larger calibration pool would shrink this "lottery tax," nor at what rate.

This round delivers that measurement: eight new independent pools (four scenes each, 133 blooms per pool, the same scale as X1/X2), three questions — how large is the pool-level spread, how are the 28 pairwise differences distributed, and what is the shape of the shrinkage with sample size n. The headline: **the 10.26% sits at the far end of this round's empirical distribution, not in the middle.** Across the 28 pool pairs, the median |D_truth| is 5.06% and the maximum is exactly 10.26% — the old pair landed on the maximum of the new 28 (a descriptive placement, not a quantile estimate; see §5). The median pairwise reference difference |D| (m7) is only 3.77%. The shrinkage matches the textbook prediction in shape: as scene groups grow from 1 to 8 scenes (blooms roughly 34 to 266; scenes ×8, blooms ×7.94), the between-group SD of the log reference falls from 8.82% to 2.95%, a ratio of 0.334 against the independent-sampling prediction 1/√8 ≈ 0.354; the four-point log-log slope is −0.507, in the neighbourhood of −1/2. The lottery tax is not mysterious: it charges at 1/√n and discounts at 1/√n.

The design was frozen before any numbers were run (data/2026-12-20-median-lottery-prereg.md), with six preregistered predictions scored at the end of §3: five hit in full, one (P4, correlation strength) missed — the correlation is real but weaker than I bet, and the reason is measured in §3.3.

## 2. Method

Definitions are unchanged from 2026-12-13: only the s=0.5 calibration scale; reference = pooled upper-cluster median / 0.25; three estimators BLIND7/BLIND3/BLINDRAW (m7/m3/raw); D_truth = log difference of the pools' pooled median true r²; D = log difference of pooled references; everything in log space, reported in percent.

New pools P1–P8 use seeds 31111–38414 (four per pool), per-scene bloom/bud counts rotating through (34,20)/(30,17)/(37,21)/(32,18), exactly 133 blooms per pool, generator bloom radius uniform on 30–49 as before. Pool-level spread is the sample SD (ddof=1) of the eight pools' log values; the pairwise distribution is all 28 pairs.

The n arm is separate: the 32 scenes' area tables and true radii are combined, and a preregistered RNG (seed 20261220) draws 200 scene groups at each group size k=1/2/4/8 (no repeated scene within a group; groups may overlap). Each group yields a pooled reference and truth statistics; I report the between-group SD of the log values and the mean bloom count per group. The rate shape is the least-squares slope of log(SD) against log(mean n). Groups share scenes and are not independent; the 200 groups are a descriptive distribution, not a basis for confidence intervals — stated in the preregistration and honoured here.

## 3. Measurements

### 3.1 Eight pools: median radius takes only three values; reference spread 3.4%

| Pool | True median r² | True mean r² | Ref m7 | Ref m3 | Ref raw |
|---|---|---|---|---|---|
| P1 | 1521 | 1578.32 | 3874.0 | 3820.0 | 3916.0 |
| P2 | 1521 | 1537.30 | 3668.0 | 3616.0 | 3804.0 |
| P3 | 1521 | 1611.12 | 3967.2 | 3836.0 | 3980.0 |
| P4 | 1600 | 1604.35 | 4087.2 | 4008.0 | 4144.0 |
| P5 | 1600 | 1585.88 | 3880.0 | 3836.0 | 3936.0 |
| P6 | 1600 | 1584.06 | 3932.0 | 3842.0 | 4052.0 |
| P7 | 1521 | 1559.10 | 3922.0 | 3870.0 | 4076.0 |
| P8 | 1444 | 1548.44 | 3740.0 | 3686.0 | 3896.0 |

Pool-level SDs: true median r² 3.61%, true mean r² only 1.65% — the median's lottery spread is 2.19× the mean's (P2 bet ≥1.3; hit with margin). The mechanism is the same as on 2026-12-13: with 133 samples per pool, the median radius lands on one of three integer steps (38 for P8, 39 for four pools, 40 for three), and one step, squared, is a five-point difference; the mean averages all 133 samples and smooths the steps away. Reference spread is the same size as the true-median spread: m7 3.38%, m3 3.12%, raw 2.77%, a maximum pairwise gap of 0.61 points (the pool-level half of P6 holds) — the lottery tax is a property of the reference statistic, not of any one detection chain.

### 3.2 Twenty-eight pairs: the old pair is the maximum

|D_truth|: median 5.06%, mean 4.01%, maximum 10.26%. |D| (m7): median 3.77%, mean 3.96%, maximum 10.82% (the P2–P4 pair). Placing the old account on this distribution: the 2026-12-13 pair's D_truth of +10.26% equals the new maximum digit for digit, and the step combination is the same — that article's X1/X2 median radii were 38 vs 40, and this round's P4 vs P8 reproduces exactly that combination (40 vs 38). Under this simulator's integer radii, a two-step difference is close to the practical ceiling for the median lottery difference (that ceiling is an artefact of integer radii and does not survive continuous size distributions; see §5). The old D of 11.69% exceeds even the new maximum by 0.87 points — directionally consistent with the old pair's reference difference carrying components beyond the lottery (the pooled-nonlinearity term measured at about 5.4 points for that pair on 2026-12-13), but this round's data cannot attribute those 0.87 points to any single component; I record the direction, not a decomposition.

So the typical lottery tax needs restating: at a pool scale of about 133 blooms, the typical two-pool reference difference is around 4 points (|D| median 3.77%), not 12. The 12% was a tail event — lottery tail plus other components. Earlier articles cited 12% as the representative cross-pool shift; against the same quantity |D|, that is about 3.1× its median of 3.77%. That correction is made here, on the record.

### 3.3 The correlation is real but truncated by the quantisation steps (P4 missed)

Preregistered P4 bet a pool-level Pearson correlation of at least 0.7 between log reference and log true median r², and a pairwise sign-agreement rate of at least 70%. Measured: pool-level correlation (m7) 0.604, pairwise 0.612 — both below 0.7; sign agreement on the preregistered口径 (including pairs with D_truth = 0) is 19/28 = 67.9%, also below the line. Recorded as a miss.

The mechanism is measurable, not a shrug: nine of the 28 pairs have D_truth of exactly zero — the two pools' median radii sit on the same step (both 39, say), so the true-median difference is quantised to zero, while the reference, built from continuous detected areas, still differs by 1.15%–7.84% (median 3.87% across those nine). Excluding those nine quantised zeros, sign agreement is 15/19 = 78.9%, above the preregistered line — but the preregistration did not specify the exclusion, so this counts only as an out-of-口径 observation, not a hit. The lesson is the same family as 2026-12-13's P1: a baseline compared against a median is itself a quantised, discrete quantity, and correlation- or sign-type metrics get truncated by the steps. Check how coarse the baseline's value set is before betting on such metrics.

### 3.4 The shrinkage rate: slope −0.507, ratio 0.334

Scene-group sampling (200 groups per size):

| k (scenes) | Mean blooms | SD median r² | SD mean r² | SD ref m7 | SD ref m3 | SD ref raw |
|---|---|---|---|---|---|---|
| 1 | 33.54 | 8.54% | 5.10% | 8.82% | 8.88% | 8.96% |
| 2 | 66.48 | 5.49% | 3.08% | 5.73% | 5.79% | 5.79% |
| 4 | 133.20 | 4.69% | 2.67% | 4.62% | 4.48% | 4.48% |
| 8 | 266.19 | 2.99% | 1.57% | 2.95% | 2.76% | 2.75% |

Monotone decreasing at every step. Four-point log-log slopes: m7 −0.507, m3 −0.544, raw −0.550, true median r² −0.478 — all inside the preregistered band −0.65 to −0.35, with a maximum cross-estimator slope gap of 0.043 (the rate half of P6 holds). SD(8)/SD(1) for m7 is 0.334 against the independent-sampling prediction 1/√8 ≈ 0.354; the measured value is slightly below the prediction, but the 200 groups share 32 scenes and are not independent, so I claim only "consistent with the 1/√n shape," not a beat. The median-versus-mean tax ratio is present at all four sizes measured (SD ratios 1.67/1.78/1.76/1.90): within these four sizes the median is always about 1.7–1.9× more expensive than the mean; whether the ratio is constant beyond them is unmeasured (see §5), and growing n shrinks the absolute tax at √n without visibly narrowing that ratio inside this range.

One口径 gap, disclosed: the k=4 between-group SD (m7 4.62%) is higher than the eight actual pools' pool-level SD (3.38%), a factor of 1.37. I offer two candidate explanations, neither quantitatively verified: mixed groups combine scenes across pools and so also sample between-pool composition differences; and a pool-level SD from only eight pools is itself a noisy estimate. They are not mutually exclusive. The rate conclusions rest on the 200-group口径; the eight-pool口径 serves as a same-magnitude cross-check (both in the 3–5% range), and the gap itself is listed as unresolved.

### 3.5 Preregistration scorecard

P1 (pool-level spread 3%–9%): hit in full — reference m7 3.38%, true median 3.61%. P2 (median tax > mean tax, ratio ≥1.3): hit in full — pool-level ratio 2.19, sampling-arm ratios 1.67–1.90 at every size. P3 (pairwise magnitudes): hit in full — |D_truth| median 5.06% inside the preregistered 3%–10% band, maximum 10.26% under the preregistered 22% cap, |D| and |D_truth| medians 1.29 points apart against a cap of 3 (all bands in the preregistration file). P4 (correlation ≥0.7, sign agreement ≥70%): missed — 0.604 and 67.9%, mechanism in §3.3 (quantised zeros are 9/28; the 78.9% excluding them is out-of-口径 only). P5 (shrinkage rate): hit in full — monotone, slope −0.507 in band, ratio 0.334 inside 0.25–0.50. P6 (estimator agreement): hit in full — pool SDs differ by at most 0.61 points, slopes by at most 0.043.

## 4. Analysis and Trade-offs

First, cross-pool reference-difference alarms now have an empirical floor. The 2026-12-13 article said an alarm threshold must sit above the lottery floor; this round quantifies the floor at a pool scale of about 133 blooms: pool SD about 3.4 points, pairwise median about 3.8 points, and an observed maximum across 28 pairs of about 11 points (an observed maximum, not a quantile — see §5). Reference differences under 5 points between two calibration batches are lottery weather; 10 points still has precedent in this round; only a difference beyond the observed maximum (about 11 points) deserves first-priority treatment as a drift incident — and that line is an empirical bound, not a statistical guarantee, to be revised upward as more pools accumulate. The earlier habit of treating 12% as the defensive line was too strict and would report tail lotteries as incidents; a line at zero would miss real drift. With a distribution in hand, the line belongs between the median and the observed tail.

Second, there are only two ways to pay the tax down, and both rates are now written down. Grow the pool: at 1/√n — in the sampling-arm口径, going from 4 scenes to 16 (blooms about 133 to 530) extrapolates the SD from 4.62% to about 2.3% (k=16 is unmeasured; this is an extrapolation along the fitted −1/2 slope, not a measurement), at four times the calibration cost, for half the tax; 64 scenes halves it again. Diminishing returns are fixed by √n. Change the statistic: the mean's tax is about half the median's (pool-level 1.65% vs 3.61%), but the reference is a median for a reason — the upper-cluster median's robustness to fragments and outlier areas is why it was chosen (the standing口径 since 2026-10-25) — so swapping it for a mean trades robustness for tax rate. This round's data supports listing per-scene-then-aggregate variants as candidates; it does not support touching the reference definition itself.

Third, the representativeness correction should propagate to how the older numbers are cited: the 2026-11-29 and 2026-12-13 cross-pool shifts should be quoted as "a tail case of about 12%, a typical value of about 4%," not as 12% alone. A single pool pair's number is one point of a distribution; using one point as a parameter is the second time this line has made that class of mistake on the pool problem (the first was mistaking the lottery for a systematic difference).

## 5. Limitations and Open Questions

- Only eight pools: the pool-level SD (3.38%) is itself a noisy estimate, the 28 pairs share eight pools and are not independent, and the maximum of 10.82% is a descriptive tail, not a quantile estimate. Pinning down tail quantiles such as P95 needs an order of magnitude more pools.
- The sampling arm's 200 groups share 32 scenes; the −0.507 slope's precision is affected by that correlation and no decorrelation was attempted. "Consistent with −1/2" is a shape judgement, not a parameter-estimation claim.
- The integer steps in median radius are a property of this simulator (radii are integer pixels): with a real sensor's continuous size distribution, D_truth would show no 9/28 quantised zeros and correlation/sign metrics should run higher, but whether the median tax ratio (about 2× the mean's) and the 1/√n rate keep the same magnitudes needs a separate measurement.
- Only the scene-count dimension of pool size was varied: densifying targets within a scene (more blooms per scene) may shrink the tax differently — the scene-level common-mode findings (2026-12-15) suggest within-scene densification and across-scene growth need not share a shrinkage shape.
- Still only the s=0.5 calibration scale: how the lottery tax varies with s (deeper scales leave fewer surviving contours, shrinking the effective sample) is unmeasured; the tax table holds for the calibration scale only.

## 6. References

- Previous work in this repository: "Decomposing the 12%" (2026-12-13 — the single +10.26% point and the decomposition this round builds on), "Borrowed Calibration Frames Borrow Another Pool's Bias" (2026-11-29 — the roughly 12% pool gap), "One Local Correction Frame Just Moves the Luck" (2026-12-12 — single-frame reference spread). Pool definitions, estimators and the reference definition are identical.
- Preregistration, bench script and raw data for this article: data/2026-12-20-median-lottery-prereg.md (frozen before the run; eight-pool seed table and six predictions), data/2026-12-20-median-lottery-bench.py, data/2026-12-20-median-lottery-bench.json (per-scene references and true radii for eight pools; all 800 scene groups), data/2026-12-20-median-lottery-posthoc.py and data/2026-12-20-median-lottery-posthoc.json (every pool-level, pairwise and rate figure recomputed from the bench raw values).
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter — detector/color_segmentation.py; simulator/generate.py (bloom radius uniform on 30–49; truth objects record each radius).

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator and measurement scripts were written by the author, experiments ran on locally generated synthetic data, and no customer data, customer images or identifiable information are involved.
