# Taking Apart the 12%: There Is No "Systematic Pool Difference" — Only the Median's Lottery

Author: Guangyi Zhao
Date: 2026-12-13

## 1. Problem and background

On 2026-11-29 I measured that two scene pools' self-calibration references differ by about 12% (X2 vs. X1: +11.5% to +12.7% across three estimators, log scale in this round), so borrowing one pool's reference for the other shifts every estimate by roughly ±6 points. Two follow-ups treated that gap as luck (cross-pool on 11-29; half-cross-pool on 12-12 merely moved the luck to a different account). But a more basic question was never decomposed: what is the 12% itself made of? Topic-pool item 38 names three candidate components — scene composition, flower size distribution, and a seed-level systematic difference. This round, pre-registered and frozen in advance (`data/2026-12-13-pooldiff-decomp-prereg.md`), runs only the s=0.5 calibration scale and takes the gap apart line by line. The headline: the largest component is the one I bet against — the pools' ground-truth median flower size already differs by +10.26%, even though both pools' radii are drawn from the same uniform distribution. The "systematic pool difference" dissolves, on inspection, into a median statistic drawing its lottery ticket once per pool, amplified verbatim by the reference definition; pooling nonlinearity adds about 5.4 more points. What can genuinely be called a scene-level shift is only about 6.5 points, and it shares the same sampling origin.

## 2. Method

Data and conventions are unchanged from the earlier work: the same two pools X1/X2 (seeds 21111–21414 and 22111–22414, four scenes each), the same three estimators BLIND7/BLIND3/BLINDRAW, reference = pooled upper-cluster median at s=0.5 divided by 0.25. Replication first: both pools' full-frame self-references match the published values exactly (X1: 3710.0/3612.0/3736.0; X2: 4170.0/4100.0/4192.0), and per-scene first-frame references match 2026-12-12's OWN(1) (X1 first scene 4636.0/4539.2/4682.0; X2 first scene 3670.0/3636.0/3776.0). The pipeline has not drifted.

All decomposition is booked in log space, in four accounts: total gap D = ln OWN_X2 − ln OWN_X1; truth size gap D_truth = the difference in pooled medians of squared bloom radii (an area proxy) — the generator records every radius, and both pools sample the same uniform 30–49 distribution; scene-mean gap D_scene = the difference of the pools' mean per-scene log references; pooling nonlinearity G = a pool's pooled log reference minus its scene-mean log reference, with composition term = G_X2 − G_X1 (by definition D = D_scene + composition; that identity is used only as an arithmetic check). A recombination experiment keeps all eight scenes' s=0.5 area tables and computes a pooled reference for all C(8,4)=70 four-scene combinations, grouped by the number k=0..4 of X2 scenes, to read off group-mean trends and within-composition spread. Six pre-registered predictions (P1–P6) are settled in §4.

## 3. Measurements

### 3.1 Truth size: same distribution, a 10.26% median gap

Ground truth blooms: X1 has 133, radius median 38, mean 38.74; X2 has 135, median 40, mean 39.444. As the area proxy r²: pooled medians 1444.0 vs. 1600.0, a log difference of +10.26%; the mean-based figure is only +3.51% (1534.28 vs. 1589.06). From one uniform distribution with about 134 samples per pool, the median lottery (38 vs. 40, a two-pixel step) becomes ten points after squaring, while the mean moves only 3.5. The total gap D is 11.69%/12.67%/11.52% across estimators; subtracting the pooled-median truth gap leaves residuals of just 1.43/2.41/1.26 points.

My pre-registered P1 bet |D_truth| ≤ 3% — true under the mean reading, thoroughly wrong under the median reading, which is the one that matches the reference. The mistake is worth stating plainly: the reference is itself a median-type statistic (an upper-cluster median), so the size baseline it must be audited against is also a median; when I placed the bet I was thinking of distribution means. The 6.75 points between the two readings are the price of median sampling noise on this bench.

### 3.2 Scene level: a ~6.5-point shift, ~5.4 points of pooling nonlinearity

Per-scene references (m7): X1 = 4636.0/3296.8/3304.0/4099.2, within-pool log SD 16.83%, range 34.09%; X2 = 3670.0/4364.0/4012.0/4184.0, SD 7.40%, range 17.32%. All three estimators show the same shape (X1 SD 15.7%–16.9%, X2 6.4%–7.4%). The scene-mean gap D_scene = 6.54%/7.11%/6.31% — barely half the total. The composition term = 5.16%/5.56%/5.22% is the other half. Identity check: D_scene + composition reproduces D per estimator (11.70 vs. 11.69; 12.67 vs. 12.67; 11.53 vs. 11.52 — rounding).

Why the nonlinearity does not cancel: G_X1 = −2.22%/−2.91%/−3.39% (pooled reference below the scene average) while G_X2 = +2.94%/+2.65%/+1.83% — opposite signs. X1 contains one high outlier scene (seed 21111, reference 4636.0, and also the highest truth median r², 1806.5): it carries a quarter of the weight in a scene average, but in a pooled median it contributes only its share of area samples and is down-weighted by the median, pulling X1's pooled reference down; X2's four scenes are more uniform, so pooling lands slightly above its average. Those 5.4 points are not anything either pool "has more of" — they are one outlier scene's weight difference between two aggregation rules, happening to carry opposite signs in the two pools and stacking into one large line. P2 (|D − D_scene| ≤ 2 points) and P3 (|composition| ≤ 1.5 points) both miss; §4 settles them individually.

### 3.3 Recombination: at fixed composition, swapping scenes spreads more than the pool gap

Group means by k (m7, log difference vs. k=0): k=0: 0 (X1 itself, n=1); k=1: +2.59% (n=16); k=2: +5.68% (n=36); k=3: +7.93% (n=16); k=4: +11.69% (X2 itself, n=1). All three estimators' group means are monotone, and the k=2 group mean is about half the total gap (5.68/6.41/6.64 vs. 11.69/12.67/11.52) — in expectation the swap effect is linear in composition share, with no threshold and no synergy. Note that k=0 and k=4 contain exactly one combination each — the two pools themselves — so the endpoint difference equals D by construction and is not evidence; the information is in the middle three groups' monotonicity and near-linearity.

The within-group spread is this section's real subject: among the 36 combinations at k=2, the reference range is 17.38% (m7) / 17.13% (m3) / 18.76% (raw) — with composition held exactly fixed (two scenes from each pool), merely choosing different scenes moves the reference by up to ~19 points, half again larger than the pool gap itself. The k=1 and k=3 groups range 11.86%–15.30%. This is the same phenomenon, at the same magnitude, as the single-frame scatter of 2026-12-12 (±10–25%): reference uncertainty lives mostly not in "which pool" but in "which scenes you happened to draw".

### 3.4 Estimator agreement

D spans 11.52%–12.67% across estimators (max pairwise difference 1.15 points), D_scene spans 6.31%–7.11% (0.80 points), the composition term 5.16%–5.56%. Neither the pool gap nor its decomposition is one estimator's temperament: three independent detection chains (kernel 7, kernel 3, no morphology) take the same account apart the same way. P6 holds.

## 4. Pre-registration ledger

- P1 (|D_truth| ≤ 3%): missed (median reading +10.26%; even the mean reading, +3.51%, slightly exceeds). The bet conflated mean and median readings; see §3.1.
- P2 (D_scene same sign as D and |D − D_scene| ≤ 2 points): missed. Sign holds; the difference is 5.15–5.56 points.
- P3 (|composition| ≤ 1.5 points): missed. Measured 5.16–5.56 points; mechanism in §3.2.
- P4 (group means monotone in k; endpoint difference within 3 points of D): holds, but the endpoint part is true by construction (k=0/4 are the pools); the evidential weight rests on the middle groups' monotonicity and near-linearity; see §3.3.
- P5 (k=2 within-group spread ≥ 4%): holds by a wide margin. Measured 17.13%–18.76%.
- P6 (estimators' D and D_scene pairwise within 3 points): holds. Max pairwise differences 1.15 and 0.80 points.

## 5. Analysis and trade-offs

First, the phrase "systematic pool difference" can retire. Of the 12%: about 10.3 points are the same magnitude as the truth median size lottery (one distribution, a two-pixel median step); about 5.4 points are a pooled median weighting an outlier scene differently from a scene average, with opposite signs in the two pools; about 6.5 points are a scene-mean shift — which itself traces to per-scene truth size draws (X1's first scene has truth median r² 1806.5 against 1296.0–1600.0 for its other three). These accounts overlap — they are different cuts of one gap, not additive shares — but they agree on the essential point: no line requires positing any systematic generative difference between the pools. The generator runs the same code and the same distribution for both; the 12% is entirely a product of sampling and of the statistic's shape.

Second, the median reference's lottery tax is now estimable. When the reference is a median-type statistic, its cross-batch comparability ceiling is set by "median sampling gap × the squaring amplification": on this bench, ~134 samples and a two-pixel radius step give roughly ten points. Earlier instalments called the cross-pool shift "the other pool's bias"; the more accurate phrase is "the other pool's draw". The deployment advice is unchanged (calibration frames must come from the target pool), but expectation management changes: even with a perfect process, reference differences of 5–10 points between calibration batches are normal, not incidents — and any drift alarm built on reference differences must set its threshold above this lottery floor.

Third, the aggregation rule now has a price tag: pooled median vs. scene average can differ by ±3 points per pool and stacked to 5.4 points here. If cross-batch comparability matters operationally, averaging (or median-ing) per-scene references before aggregating removes one layer of outlier-weight difference compared with throwing all area samples into one pool and taking a median. This round's data support listing "scene-level aggregation" as a candidate convention — but it remains exposed to single-frame lottery (measured at ±10–25% on 12-12); changing the aggregation rule does not waive the tax, it moves it from the composition line back to the scene line.

## 6. Limitations and open problems

- The three accounts are overlapping cuts of one gap, not an orthogonal decomposition (the truth size gap enters both the scene shift and the pooling account). This round reports magnitudes per reading, not a formal variance decomposition (e.g. a permutation-based ANOVA split), which remains undone.
- Still only two pools and eight scenes; the distribution of the median lottery gap D_truth under repeated multi-pool sampling is unmeasured — this round's +10.26% is one draw, not a distribution parameter.
- Truth size uses bloom radii only; upper-cluster composition is also affected by buds and fragments, and median r² is an area proxy rather than the detected area itself. The 1.26–2.41-point residuals include that proxy error, not decomposed further.
- Recombination combinations reuse one set of area tables and are not independent; within-group ranges are descriptive spreads, not confidence intervals.
- Conclusions hold for this simulator's profile: the integer-pixel radius steps that amplify median gaps are this bench's shape, and the lottery tax's magnitude under continuous real-world size distributions needs its own measurement. The ordering — check the statistic's reading before invoking a systematic difference — does not depend on that number.

## 7. References

- Pre-registration: `data/2026-12-13-pooldiff-decomp-prereg.md` (frozen before the run).
- Raw data: `data/2026-12-13-pooldiff-decomp-bench.json` (per-scene references and truth radii; all 70 recombination references). Post-hoc summary: `data/2026-12-13-pooldiff-decomp-posthoc.json` and its script (every decomposition figure recomputed from the raw bench values).
- Earlier instalments: 2026-11-29, "A Borrowed Calibration Frame Borrows the Other Pool's Bias" (the 12% gap and cross-pool shift); 2026-12-12, "Adding One Local Frame Just Moves the Luck" (single-frame reference scatter ±10–25%); 2026-11-25 (scene-level bias).
- Detector and generator: the Bloom-Counter repository, `detector/color_segmentation.py`, `simulator/generate.py` (bloom radii uniform 30–49; truth objects record each radius).

---

Author: Guangyi Zhao. The experiments, data, and text in this article are the author's own clean-room work: simulated scenes are synthesized by the author's own generator, and the detection and estimation code is from the author's own repository. No client information is involved.
