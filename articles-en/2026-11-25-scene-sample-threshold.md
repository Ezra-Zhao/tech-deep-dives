# More Samples Won't Certify a Scene: A 40-Bloom Scene Still Misses by 15%, Because the Bias Lives in the Scene

Author: Guangyi Zhao
Date: 2026-11-25

## 1. Background

An earlier entry in this series (2026-11-12) left an uncomfortable data point on the table. Two scenes in a low-density pool — seeds 3313 and 3414, each with only 9 blooms and 5 buds — were already off by +15.31% and +11.93% at s=1.0, the native distance where no scaling has happened yet. The disagreement between my two scale estimators, BLIND7 and BLIND3, was −0.47% and −0.05%: deep inside the GREEN band. The guard saw nothing, and the estimates were bad (in this pipeline, a relative error above 10% counts as BAD).

The obvious explanation was sampling noise. With 9 blooms, the upper-cluster median is the middle value of nine numbers; which nine blooms the scene happens to contain is a lottery. If that explanation held, the fix would be equally obvious: set a minimum sample size for per-scene deployment, and refuse to trust any scene whose upper cluster falls below it. This article tests that prescription. I measured how the per-scene error distribution of the upper-cluster median actually varies with the upper-cluster sample count, and I ran a pre-registered threshold rule to see whether any minimum sample size can certify a scene.

The short answer: it cannot. Scanning candidate thresholds from 8 to 30 under the frozen rule, none qualified. Scenes with at least 30 upper-cluster samples still produced a 6.25% BAD rate in the deployment band, and the single worst point at native distance came from a scene with 40 blooms (seed 6264, +14.81%, disagreement −0.03%). Sample count is a risk factor, not a certificate. Small scenes do fail more often — but the dominant term in the error budget is a per-scene offset that does not move when you change scale, and no recount of the same flowers will remove it.

## 2. Method

The design was frozen in a pre-registration file before any numbers were run (data/2026-11-25-scene-sample-prereg.md), including the threshold rule and six predictions scored at the end of this article.

Everything else is inherited unchanged from the earlier bench: the Bloom-Counter simulator, BLIND7 (kernel 7, reference REF7=3806.0) and BLIND3 (kernel 3, reference REF3=3740.0), 2-means blind clustering over contour areas, the upper-cluster median inverted to a scale estimate ŝ. Disagreement is div = ŝ7/ŝ3 − 1; the BAD line is 10%; the tiers are GREEN up to 2%, AMBER 2–15%, RED above 15%. I diffed the estimator code against the 2026-11-12 and 2026-11-24 benches — references and clustering are byte-identical. The only addition is bookkeeping: every per-scene point now also records the upper-cluster counts n_up7 / n_up3, the upper medians themselves, and their relative area errors. The estimator did not change; the ledger did.

One variable was manipulated: the nominal number of blooms per scene. Buds were paired at roughly 0.56 per bloom (about 36% of targets, matching the standard scenes in this series). Seven size levels, eight independent scenes each, 56 scenes total, all seeds new (the 62xx block):

| Level | Nominal (blooms, buds) | Seeds | n_up7 at s=1.0 |
|---|---|---|---|
| L1 | (6, 3) | 6211–6218 | 6 |
| L2 | (9, 5) | 6221–6228 | 9 |
| L3 | (13, 7) | 6231–6238 | 13 |
| L4 | (19, 11) | 6241–6248 | 19 |
| L5 | (28, 16) | 6251–6258 | 28 |
| L6 | (40, 22) | 6261–6268 | 40 |
| L7 | (56, 31) | 6271–6278 | 55–56 |

Each scene was rendered at 15 scale steps from 1.0 down to 0.07, giving 840 per-scene points: 696 with an estimate and 144 with none (NOEST: 10/336 in the main band, 32/224 in the failure band, 102/280 in the low band — all kept on the books). Placement matched the nominal counts exactly in every scene. Bands were defined before the run: the main band is s ≥ 0.35 (six steps, the deployment candidate range), the failure band is 0.30–0.22, and the low band is descriptive only. Upper-cluster counts were binned as B1 ≤ 9, B2 10–14, B3 15–21, B4 22–31, B5 ≥ 32.

The threshold rule, also frozen: candidates T ∈ {8, 10, 12, 15, 18, 22, 26, 30} applied to n_up7. A threshold qualifies in the main band only if the retained points simultaneously show a BAD rate at most 5%, a p90 absolute error at most 10%, and a retained count of at least 30. The smallest qualifying T would be reported as T*. If none qualifies, the honest output is "no threshold in the candidate set" — no post-hoc loosening. The same rule was re-run on the s=1.0 step alone, with the retained-count floor lowered to 10.

## 3. Measurements

### 3.1 At s=1.0, bad points do not care about sample size

Start at native distance, where the 3313/3414 case occurred. Across the 56 scenes, err7 has median +3.99%, interquartile range 8.21 points, and 10 BAD points (17.86%). By level:

| Level | n_up7 | Median err7 | Max |err7| | BAD |
|---|---|---|---|---|---|
| L1 | 6 | +5.03% | 20.71% | 3/8 |
| L2 | 9 | +1.71% | 19.05% | 1/8 |
| L3 | 13 | +5.18% | 13.05% | 2/8 |
| L4 | 19 | +5.39% | 10.41% | 1/8 |
| L5 | 28 | +3.33% | 12.27% | 2/8 |
| L6 | 40 | +2.61% | 14.81% | 1/8 |
| L7 | 55–56 | +4.53% | 8.32% | 0/8 |

Every level's median sits in a +1.7% to +5.4% positive band; none returns to zero. Every level except the largest contributes at least one BAD point. The ten bad points, in full: seed 6218 at +20.71%, 6223 at +19.05%, 6264 at +14.81%, 6213 at +13.57%, 6233 at +13.05%, 6252 at +12.27%, 6258 at +11.21%, 6237 at +11.20%, 6242 at +10.41%, and 6217 at −13.00%. Their disagreements span −0.62% to −0.03% — all ten are GREEN (GREEN grades the disagreement tier, not the error; by error, all ten are BAD by definition). Both estimators read the same flowers, so when a scene runs high, they run high together and the disagreement guard stays silent. That is exactly the 2026-11-12 failure shape, except this time the casualty list includes scenes with 28 and 40 upper-cluster samples.

The area-level view explains the center: the upper-median area error at s=1.0 has median +8.15% and max +45.71%, which after the square root is the +3.99% median bias in ŝ. The positive center is written into the areas themselves — this batch of scenes has upper medians about 8% above the REF7 reference. That is a calibration offset between the frozen reference and this scene population, not any single scene's fault.

### 3.2 Binned by sample count: a gradient, not a dose response

Binning the main band (326 estimated points) and the s=1.0 step by upper-cluster count:

| Bin | n_up7 | Main-band points | Main BAD rate | Main IQR | s=1.0 BAD rate | s=1.0 IQR |
|---|---|---|---|---|---|---|
| B1 | ≤9 | 88 | 29.55% | 11.72 pts | 25.00% | 10.01 pts |
| B2 | 10–14 | 48 | 25.00% | 4.41 pts | 25.00% | 3.51 pts |
| B3 | 15–21 | 46 | 4.35% | 7.94 pts | 12.50% | 7.85 pts |
| B4 | 22–31 | 48 | 16.67% | 8.67 pts | 25.00% | 7.28 pts |
| B5 | ≥32 | 96 | 6.25% | 7.40 pts | 6.25% | 7.04 pts |

The end-to-end contrast is real: B1 fails at four to five times the B5 rate, and the worst single error (+20.71%) sits in B1. But the middle is not monotone — B3 (4.35%) beats B4 (16.67%), and B4 at s=1.0 is back at 25%. With 46 to 96 points per bin, those BAD rates carry wide sampling error of their own, and I am not going to dress up the B3 dip as a sweet spot at 15–21 samples. Spearman's rho between n_up7 and |err7| is −0.261 in the main band (n=326, p ≈ 1.1e-6) and −0.237 at s=1.0 (n=56, p ≈ 0.073, not significant at the usual line). The direction is right; the strength is weak. Sample count explains a minority of the error distribution.

### 3.3 The threshold scan: every candidate fails

Applying the frozen rule in the main band:

| T | Retained | BAD rate | p90 |err7| | Qualifies |
|---|---|---|---|---|---|
| 8 | 285 | 12.63% | 11.17% | No |
| 10 | 238 | 11.76% | 10.51% | No |
| 12 | 236 | 11.02% | 10.38% | No |
| 15 | 190 | 8.42% | 9.70% | No |
| 18 | 190 | 8.42% | 9.70% | No |
| 22 | 144 | 9.72% | 9.93% | No |
| 26 | 144 | 9.72% | 9.93% | No |
| 30 | 96 | 6.25% | 8.57% | No |

The p90 condition passes from T=15 upward; the BAD-rate condition never does. It improves from 12.63% to 6.25% and stalls above the 5% line. The s=1.0 scan fails the same way — the best candidate is T=30 at 6.25% (1/16). Under the pre-registered rule, the deliverable answer to "what is the minimum sample size?" is: there isn't one in the candidate set. T* does not exist.

One post-hoc sensitivity note, clearly labeled as not part of the registered verdict: if the BAD-rate line were loosened to 10%, T=15 would qualify in the main band (8.42%, p90 9.70%), but the s=1.0 step alone would still need T=30. Even with a wider ruler, the threshold is expensive and only covers the main band pooled across scales, not the single native-distance reading.

### 3.4 Decomposition: the error is a property of the scene

The decisive analysis is a variance split. Averaging each scene's err7 over the six main-band scales gives 56 scene offsets: median +3.59%, ranging from −13.36% (seed 6217) to +19.80% (seed 6218); 23 of 56 scenes average above +5%, and 15 average negative. Now compare spreads: within a scene, across scales, the standard deviation of err7 has a median of just 0.74 percentage points — while the standard deviation across all main-band points is 6.45 points. A scene's error at s=1.0 essentially fixes its error at every other main-band scale. Almost all of the variance lives between scenes, not between measurements.

The generator's source code matches this shape. Each flower's radius is drawn independently per scene (rng.integers(30, 50) in generate_image, simulator/generate.py), and every scaled version of a scene is the same photograph shrunk — the same flowers at every step. So a large share of what I set out to measure as "per-scene sampling error" is not measurement sampling at all: it is which flowers the scene happened to draw. That draw is baked into the image; remeasuring it at another scale a hundred times changes nothing. More blooms can only shrink the median estimator's fitting noise against a fixed population — they cannot recenter the population. L6's 40 blooms simply run large as a set, and +14.81% is what that looks like. This is also why the correlation in §3.2 is weak: the part that responds to sample size is real, but it is not where most of the variance lives.

### 3.5 The failure band: sample size is not even wrong there

In the failure band (s = 0.30–0.22), 192 estimated points show a 73.44% BAD rate and a +13.90% median err7, while BLIND3 over the same steps stays at 6–13% BAD (at s=0.30, err3 median +1.90%). That is BLIND7's known failure — kernel 7 kills the buds, 2-means splits the bloom cluster — and it has nothing to do with counts. Conditioning on sample size makes it look worse, not better: among the 31 failure-band points with n_up7 ≥ 22, the BAD rate is 96.77% (30/31) with median err7 +15.40%. With plenty of samples, the split is cleaner and the failure more consistent.

A counting footnote seals it. At s=1.0, the ratio n_up7 to true blooms has median exactly 1.0, with 53 of 56 scenes matching count-for-count. In the failure band, the same ratio's median drops to 0.5 (quartiles 0.444–0.579): the "upper cluster" holds only half the blooms, because the other half was split into the lower cluster. Down there, the threshold variable no longer counts what it claims to count.

## 4. What I take from this

Three deployment rules, each tied to the numbers above.

First, do not sell a sample-size threshold as a per-scene certificate. Under the frozen rule there is none; under a loosened post-hoc rule, a scene with 40 upper-cluster samples still produced a +14.81% miss at native distance. A rule of the form "enough samples, trust the scene" protects the average across scenes. It does not protect any individual scene, and per-scene deployment is precisely the individual case.

Second, sample count still earns its keep as triage. B1 and B2 fail at 25–30%; B5 fails at 6.25%. Sending small-sample scenes to pooling or review first is a rational sort order — as long as the exit from triage is a different kind of check, not "collect more of the same flowers and pass".

Third, certifying a scene requires evidence from inside the scene that does not share the flowers' area distribution. This is where the 2026-11-06 marker result connects: a known-size disc does not participate in the bloom draw, so its reading can disagree with a scene that is fooling every area-derived statistic at once. This round adds the negative space around that result — the upper median, the inter-estimator disagreement, and the sample count are all functions of the same areas, and all three are blind to a scene-level offset in their own ways.

Scoring the six pre-registered predictions:

- P1, half credit. I predicted the B1 interquartile range at s=1.0 would be at least 1.5 times B5's, with a ≥12% point in the small bins. The extreme point showed up (+20.71%), but the IQR ratio is 1.42 (10.01 vs 7.04 points), short of 1.5. The widening is real; I overestimated it.
- P2, full credit, exceeded. I predicted at least half of the s=1.0 BAD points would sit in GREEN. All 10 of 10 do. In the main band it is 49 of 54.
- P3, missed. I predicted a qualifying threshold at T* ≤ 22. No candidate from 8 to 30 qualifies; T* does not exist. This is my largest forecasting error in this round — I had implicitly assumed sampling noise was the main term, and the decomposition in §3.4 says otherwise.
- P4, full credit, exceeded. I predicted failure-band points above the threshold would still fail at ≥20%. The measured rate is 96.77%.
- P5, full credit. I predicted the B5 median at s=1.0 would land between 0 and +8% rather than near zero. It is +3.16%: the bias floor does not wash out with sample size.
- P6, full credit. The count ratio at s=1.0 has median 1.0 (53/56 exact); in the failure band it falls to 0.5, outside the registered interval.

## 5. Limitations and open questions

First, all of this describes one simulator. Its bloom radii are drawn uniformly from 30 to 50; real fields have tighter within-plot distributions but plausibly larger plot-to-plot and cultivar-to-cultivar center shifts. The missing-threshold conclusion should travel in direction, not in magnitude.

Second, eight scenes per level makes for wide intervals on every binned rate. I treated the B3/B4 inversion as noise rather than inventing a mechanism for it. Strictly, the verdict is "no threshold under this frozen rule on this data", not a proof that no sample size could ever suffice — the largest level (55–56 samples) had zero BAD points at s=1.0 in its eight scenes, and whether a plateau appears above that is beyond this run's reach.

Third, I did not split the scene offset into its two candidate sources: the radius draw itself, and contour-area noise from petal rendering (identical radii do not produce identical contour areas). The split is straightforward — compare the ground-truth radius lists against the measured upper medians — and it is a natural follow-up.

Fourth, the threshold question was only asked of BLIND7. BLIND3's bias floor has a different shape: it is far more stable in the failure band, yet at s=1.0 its BAD rate (21.43%) is slightly worse than BLIND7's (17.86%). Its numbers are in the per-scale table of the posthoc file, but I did not run the threshold machinery on it.

## 6. References

- Pre-registration for this round: data/2026-11-25-scene-sample-prereg.md (frozen before the run; threshold rule and predictions P1–P6).
- Raw data: data/2026-11-25-scene-sample-bench.json (56 scenes × 15 scales, 840 per-scene points with upper-cluster counts, medians, and both estimators' errors); summary: data/2026-11-25-scene-sample-posthoc.json; bench and summary code: data/2026-11-25-scene-sample-bench.py, data/2026-11-25-scene-sample-posthoc.py.
- Prior entries in this series: 2026-11-12 (scenes 3313/3414 off by +15.31%/+11.93% at s=1.0 with invisible disagreement), 2026-11-06 (the known-size marker guard), 2026-10-25 (the original calibration of BLIND7/BLIND3 and REF7=3806.0/REF3=3740.0).
- Simulator source: Bloom-Counter repository, simulator/generate.py (bloom_radii drawn per scene via rng.integers(30, 50)); detector morphology: detector/color_segmentation.py.

---

Author: Guangyi Zhao. The experimental design, bench code, and data in this article are the author's own clean-room work, produced with a self-built simulator on synthetic images. No customer data or third-party restricted material is involved.
