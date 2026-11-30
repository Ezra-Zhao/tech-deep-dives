# The Alarm Line Was Drawn Backwards: A Connected-Component Count Guard, Measured — Fragmentation Peaks at s=1, and the Ratio Falls by s=0.8

Author: Guangyi Zhao
Date: 2026-11-28

## 1. Problem and background

BLINDRAW — the estimator in this series that works directly on the raw mask's connected-component pixel areas, with no morphology — has a fault I never isolated cleanly: near s=0.8 it sometimes fragments. Petals split into pieces in the mask, the fragments drag the upper-cluster median down, and the inferred scale factor ŝ is underestimated by roughly 20%. Across five earlier datasets the episode appeared in three and not in two: one pool hit −26.6% at s=0.8, another was nearly clean at the same tier. The 2026-11-13 article left the question in its limitations: how does onset depend on scene composition?

Paired with it was an untested alarm idea. Fragmentation multiplies connected components, so a natural guard is to count them: RAW component count divided by a reference count (true blooms, or the deployment-available BLIND7 upper-cluster count), alarm when the ratio runs high. It sounded obvious, and I had half-believed it would at least work as a coarse screen. But it rests on a premise nobody had checked: that fragmentation worsens as s shrinks, so the ratio rises at the tier where things break. This round I froze a preregistration (`data/2026-11-28-fragmentation-guard-prereg.md`) before running anything, and measured both questions together: (1) is the s=0.8 onset scene-level? (2) what is the discrimination of the count guard under its two frozen rules — an absolute line R ≥ 1.30, and a relative line, 30% above the same scene's s=1.0 baseline?

Short version: onset is indeed scene-level — at one tier, one whole pool is clean and the other breaks three times out of four. But the count guard fails in both directions: the absolute line flags all 64 points, the relative line flags none. The reason is not a badly tuned threshold. It is direction. Fragmentation is worst at s=1.0 itself; as s shrinks the fragments glue back together and the ratio falls monotonically. The alarm line was drawn backwards.

## 2. Method

Series conventions unchanged: BLINDRAW on connected-component pixel areas, legacy reference 3718.5; BLIND7 with kernel 7, reference 3806.0; both infer ŝ from the blind 2-means upper-cluster median; BAD means |relative error| > 10%.

New data: two new pools W1/W2, four never-used seeds each (11111–11414, 12111–12414), standard composition, generator truth booked per scene — nominal and actual counts agree scene by scene, totalling 268 blooms and 152 buds. Eight scale tiers: 1.0, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.5, with 0.8 the tier of interest and neighbours mapping the transition. Every scene × tier point (64 in all) gets its own RAW error and both ratios (R_truth = RAW components / true blooms; R_proxy = RAW components / BLIND7 upper-cluster members), with pooled figures reported alongside.

Alarm rules frozen before the run: absolute, FLAG when R ≥ 1.30; relative, FLAG when R_rel — the point's R relative to the same scene's s=1.0 R — is ≥ +30%. Discrimination is scored over the 64 per-scene points. Six preregistered predictions (P1–P6) are settled in Section 4.

## 3. Measurements

### 3.1 Onset is scene-level: at s=0.8, W1 is clean and W2 breaks three times

Per-scene RAW errors at s=0.8: W1's four scenes read −4.51%, +5.10%, +1.35%, −6.63% — all inside ±10%. W2's read −21.76%, +0.89%, −24.60%, −22.86% — three BAD. Same tier, same generator, same composition band; onset splits by pool, not by fractions of scenes everywhere. Pooling hides half of this: pooled W1 is +1.21% (nothing to see), pooled W2 is −23.71%.

The full BAD map (30 of 64 points): s=1.0 and s=0.9 contribute 8 each (every scene), s=0.85 contributes 7, s=0.8 contributes 3 (all in W2), and the remaining 4 are one scene (11212) running +11.8% to +12.2% at s=0.5–0.75 — a positive bias unrelated to fragmentation, mechanism not isolated, logged only. In other words, on this bench RAW's main battlefield is not 0.8 at all. High-tier fragmentation (0.85–1.0) is an all-scene, roughly −52% to −55% standing condition; s=0.8 is the tail of its retreat, and how cleanly it retreats is the scene-level part.

### 3.2 The ratio falls monotonically with s: fragmentation peaks at s=1

Pooled R_truth is nearly identical across pools (pairs below are W1 / W2): 2.92 / 2.99 at s=1.0, 2.80 / 2.88 at 0.9, 2.53 / 2.52 at 0.85, 2.11 / 2.28 at 0.8, 1.74 / 1.79 at 0.75, and 1.57 in both at 0.5. At s=1 a bloom averages almost three components (buds add to the numerator as well); as s shrinks and features blur, fragments re-merge under resampling into whole blooms, and the ratio descends to the composition baseline (blooms+buds)/blooms ≈ 1.57 — matching the s=0.5 measurement digit for digit.

The ratio does carry fragmentation information — Spearman −0.82 against signed error, +0.72 against |error| over the 64 points — but it is confounded by s itself: most of what it encodes is "how near is this tier", not "did this scene fragment at this tier".

### 3.3 Both frozen rules fail, in opposite directions

Absolute line R ≥ 1.30: every one of the 64 points is ≥ 1.57, so FLAG 64/64 — sensitivity 1.000, false-flag rate 1.000. The line puts the composition baseline (buds legitimately counted as components) inside the alarm zone. It is equivalent to no line at all.

Relative line R_rel ≥ +30%: every point's R_rel is negative or near zero (maximum +4.35%, scene 12111 at s=0.9), so FLAG 0/64 — sensitivity 0.000, false-flag rate 0.000. The rule assumes fragmentation lifts the ratio above baseline at the breaking tier; the measured direction is the opposite. The baseline tier, s=1.0, is itself the worst-fragmented tier, so every farther tier's ratio can only be lower. A relative alarm anchored to the worst tier is structurally incapable of firing.

One lead survives, inside a single tier: at s=0.8 alone, BAD scenes have R of 2.29 / 2.31 / 2.36 against 2.00–2.18 for clean scenes — no overlap. But a boundary near 2.2 is visible only after seeing the data. It is a post-hoc observation, earns no credit this round, and stands only as a candidate hypothesis (within-tier ratio ranking) for a future preregistered test.

### 3.4 The two denominators degenerate into one on this bench

R_proxy equals R_truth at all 64 points, digit for digit: BLIND7's upper-cluster membership count equals the true bloom count at every scene and tier. So the preregistered "deployment decay" question (P4) was never actually exercised here — the morphological estimator's cluster count is lossless on this bench, and the proxy denominator is the truth denominator. What the guard would do with a noisy denominator in real deployment remains unknown; the bench verdict alone is already a rejection.

For contrast, BLIND7 itself posts 8/64 BAD per-scene points with max |error| 11.97% this round: the closing operation glues fragments back into whole blooms as designed. Fragmentation is RAW's disease, not the pipeline's.

## 4. Preregistration scorecard

- P1 (onset is scene-level): hit. At s=0.8, 3 BAD points and 3 points within ±5% coexist, split by pool (W1 0/4, W2 3/4).
- P2 (pooled replication: both pools negative, at least one ≤ −10%): half. W2 pooled −23.71% qualifies, but W1 pooled is +1.21% — "both negative" fails. The pooled sign is itself a draw over scene composition, which is what this round set out to isolate.
- P3 (R_rel discrimination: sensitivity ≥ 0.80, false-flag ≤ 0.20): missed, structurally. Measured sensitivity 0.000. The direction assumption was wrong, not the threshold.
- P4 (deployment decay ≤ 0.20): literally hit, no information. The two ratios are identical (Section 3.4); zero decay is a bench degeneracy, not a property of the guard.
- P5 (transition is monotone-worsening or a valley over 0.9–0.7; back inside ±6% at 0.65): missed. The measured shape is monotone recovery from −55% at the high tiers; at 0.65, W1's +5.18% qualifies and W2's +6.02% misses the band by 0.02 points.
- P6 (R at s=1.0 exceeds R at s=0.5 by ≥ 0.5): hit. The gaps are 1.35 and 1.41 — but the meaning inverts the original idea: the ratio's sensitivity to fragmentation is exactly what proves the peak sits at s=1.0.

One clean hit, one half, one vacuous literal hit, three misses. That scorecard is itself a main output of the round: my directional intuition for the count guard (farther → more fragmented → ratio rises) was wrong, and it was wrong because I drew an alarm line before measuring the ratio's baseline curve against s.

## 5. Analysis and trade-offs

First, the first step in guard design is not choosing a threshold; it is measuring the baseline curve. Every "alarm when the ratio runs high" guard silently assumes the ratio is stationary in the healthy state. Here the ratio drifts almost twofold (2.99 → 1.57) under a fully predictable mechanism, and the drift dwarfs the within-tier signal from actual onset (about 0.2–0.3 at s=0.8). Any threshold set without that curve is fighting the drift, not the fault.

Second, a relative baseline must be a healthy baseline, not a convenient one. I anchored R_rel at s=1.0 because calibration frames live at near tiers and it is "always at hand" — and it is precisely the tier where the phenomenon under test is at its maximum. A relative alarm's anchor has to sit at the phenomenon's zero: for fragmentation, that is a far tier where fragments have fully re-merged, or a same-image morphological reading — not the near tier.

Third, when pooled signs are unreliable, the per-scene distribution is the unit of reporting. P2's failure mode is worth keeping: two compositionally similar pools give opposite pooled signs at the same tier. Run only W1 and the headline is "0.8 is fine"; run only W2 and it is "0.8 reproduces at −24%". Both would have data. The earlier five-dataset record of three-on, two-off episodes is consistent with exactly this lottery structure.

One actionable candidate remains: within-tier ranking of R (the Section 3.3 lead). For it to count, it must survive a preregistered retest on new scenes with frozen tier and frozen boundary — and it first needs an answer to the denominator question this bench could not pose: whether the ranking survives a denominator that carries its own error. That requires either injecting known error into the denominator or moving to a bench where the clustering genuinely miscounts.

## 6. Limitations and open problems

- The conclusion binds to this simulator's profile: the fragmentation peak at s=1 is a joint product of this generator's petal shapes and INTER_AREA resampling. A real camera chain (lens blur, sensor noise, JPEG) may move the peak. The methodological conclusion — measure the baseline curve before drawing the line — does not depend on where the peak sits.
- R_proxy degenerated to R_truth on this bench; deployment discrimination with a noisy denominator is untested (Section 3.4). A denominator-error injection control was not run.
- Scene 11212's +12% low-tier positive bias is unisolated: one scene, four coherent tiers, not shaped like random noise. Mechanism (composition? buds leaking into the upper cluster?) left open.
- The within-tier ranking lead is post-hoc and unvalidated by preregistration; it must not be deployed as a conclusion.
- No end-to-end deployment F1 was measured this round: what was rejected is the guard's alarm discrimination, not its indirect effect on deployment decisions.

## 7. References

- Preregistration: `data/2026-11-28-fragmentation-guard-prereg.md` (frozen before the run).
- Raw data: `data/2026-11-28-fragmentation-guard-bench.json`; post-hoc summary: `data/2026-11-28-fragmentation-guard-posthoc.json` and its script.
- Earlier in this series: 2026-10-25, "Can You Trust an Estimated s?" (RAW fragmentation at s=1.0, 445 components; self-merging at s ≤ 0.65); 2026-11-13, "Four Calibration Frames Recover Nine-Tenths of the Transfer Bias" (source of the s=0.8 partial fragmentation at −20.71%); 2026-11-26, "All Three Estimators Recalibrated" (the s=0.8 fragmentation tier cancelling against positive tiers in the mean).
- Detector and generator: the Bloom-Counter repository, `detector/color_segmentation.py` and `simulator/generate.py`.

---

Author: Guangyi Zhao. The experiments, data, and text in this article are the author's own clean-room work: scenes were synthesized by the author's own generator, detection and estimation code is from the author's own repository, and no client information is involved.
