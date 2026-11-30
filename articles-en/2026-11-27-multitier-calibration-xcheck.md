# Five Calibration Frames Cross-Checking Each Other: The Bad Frames Were Caught — After My Frozen Rule Killed the Good Ones First

Author: Guangyi Zhao
Date: 2026-11-27
Subject: Cross-validating multi-scale calibration frames for an area-median scale estimator: fragmentation contamination at s=0.8 and s=1.0, a leave-one-out median rule that fails at 40% contamination, and an iterative-peeling fix

## 1. Problem and background

Every recalibration in this series so far used exactly one calibration frame: arrive at a new site, shoot one frame at the known distance s=0.5, and derive a fresh reference from it (the 2026-11-13 and 2026-11-26 installments). That procedure has a blind spot nobody had tested: what if the calibration frame itself is bad? s=0.5 turned out to be a safe scale, but that is hindsight. BLINDRAW fails structurally at s=1.0 — petal fragmentation puts its error at roughly −52% to −55% under the old reference — and it has a partial-fragmentation transition band around s=0.8 worth another −20% to −40%. If site conditions forced me to shoot my one calibration frame at 0.8 or 1.0, the derived reference would come out 30% to 80% too small, and a single-frame procedure has no second reading that could notice. The bad reference would be treated as ground truth for an entire deployment.

This installment expands calibration from one scale to five (s = 1.0, 0.8, 0.65, 0.5, 0.4, one frame each) and measures three things. First, how far apart the five implied references are (each scale's pooled upper-cluster median divided by s²). Second, whether a cross-check rule frozen before the run can identify and reject the fragmented calibration frames. Third, how much contamination propagates when s=0.8 is the only scale available for calibration. The headline results: the fragmentation contamination is deeper than I preregistered (the s=0.8 implied reference is low by 47% and 66% in the two pools); the frozen cross-check rule did catch the bad frames, but its own reference point was contaminated, so it also killed all three good BLINDRAW frames — the rule as a whole fails; an iterative variant, written after the fact and labeled as such, is what actually balances the books. The most valuable finding here is not "more frames help." It is that a validation rule's reference set has to be proven clean before the rule is trusted.

## 2. Method

The preregistration was frozen to disk before any numbers were run (data/2026-11-27-multitier-calibration-prereg.md), including the calibration scales, the validation rule, and six predictions, P1 through P6, scored honestly in section 4.

The bench and estimators are unchanged from the rest of the series: BLIND7 (kernel 7, old reference 3806.0), BLIND3 (kernel 3, old reference 3740.0), and BLINDRAW (no morphology, connected-component pixel areas, old reference 3718.5), each running a blind 2-means split and taking the upper-cluster median to back out ŝ. BAD means an absolute relative error above 10%. The new data are two fresh pools of four scenes each, with seeds never used in any earlier installment: V1 is 9111 (34,20), 9212 (30,17), 9313 (37,21), 9414 (32,18), landing 209 targets in the generated ground truth; V2 is 10111 (35,19), 10212 (31,18), 10313 (36,20), 10414 (33,19), landing 211.

The frozen cross-check rule: for each scale c, compute its implied reference's relative deviation from the median of the other four scales' implied references; flag it if the absolute deviation exceeds 10% (in area terms). The rule may use only the five calibration readings themselves, never the evaluation results. Four reference schemes are compared: (a) the single s=0.5 frame (current practice); (b) the single s=0.8 frame (the constrained case); (c) the median of all five implied references (naive multi-frame); (d) the median after dropping flagged frames. The healthy band was defined in advance as s = 0.65, 0.4, 0.35 — 0.8 sits next to a calibration scale and 0.5 is itself a calibration scale, so neither may testify in the healthy-band average; the main band is the seven scales from 0.65 down to 0.22.

## 3. Measurements

### 3.1 Implied references: the morphology estimators agree across all five scales; RAW collapses at two

| Pool | Estimator | 1.0 | 0.8 | 0.65 | 0.5 | 0.4 |
|---|---|---|---|---|---|---|
| V1 | BLIND7 | 4276.0 | 4330.5 | 4347.9 | 4260.0 | 4243.7 |
| V1 | BLIND3 | 4220.0 | 4254.7 | 4226.0 | 4184.0 | 4165.6 |
| V1 | BLINDRAW | 856.0 | 2301.6 | 4329.0 | 4420.0 | 4443.7 |
| V2 | BLIND7 | 3965.0 | 3929.7 | 3917.2 | 3896.8 | 3815.6 |
| V2 | BLIND3 | 3912.0 | 3878.9 | 3871.0 | 3840.0 | 3756.2 |
| V2 | BLINDRAW | 750.0 | 1333.6 | 3912.4 | 3968.0 | 3925.0 |

BLIND7 and BLIND3 hold their five implied references in a tight band: across both pools, all twenty estimator-by-scale deviations from the median of the other four sit between −3.1% and +1.9%. Morphological closing welds the fragments back into whole flowers, so neither 1.0 nor 0.8 is a fragmentation threat to them — for the morphology pair, which calibration scale you pick is a one-to-two-point decision.

RAW tells a different story. Its s=1.0 implied reference is 856.0 and 750.0, deviations of −80.4% and −80.9%: at native scale the petals shatter into small pieces (397 connected components against 209 true targets in V1), and the upper-cluster median is dragged down to a fifth of the truth. The s=0.8 frame is partially fragmented: implied references 2301.6 and 1333.6, deviations −47.4% and −66.0%. Note the depth difference between pools at the same scale — under the old reference, RAW's ŝ error at 0.8 is −21.3% in V1 but −40.1% in V2. The transition band's depth moves with scene composition, which was an open question from 2026-11-26; this run supplies its first two depth readings. RAW's remaining three scales (0.65, 0.5, 0.4) agree with each other to 2–3%, the same grade as the morphology pair.

### 3.2 The frozen cross-check rule: every bad frame caught, every good RAW frame killed

Running the frozen rule produces this flag distribution: BLIND7 and BLIND3 get zero flags in both pools, clean. BLINDRAW gets all five scales flagged in both pools. The 1.0 and 0.8 flags are correct. The 0.65, 0.5, and 0.4 flags are false — those frames' computed deviations come out at +28.8% to +51.3%. Across both pools that is 10 flags, 4 true and 6 false, and scheme (d) cannot even produce a reference for RAW, because no frame survives.

The false-flag mechanism is easy to see once it has happened, and it was baked into the rule's design: when a good frame is checked, its "other four" set contains the two bad readings (856 and 2301), so the median of the others is pulled down to about 70% of the good frames' level, and the good frame then appears to sit 30% too high. With bad readings at two out of five, the leave-one-out reference median itself stands in the contaminated zone — I was measuring with a bent ruler, and everything measured crooked. This is a structural defect, not a tuning problem: a leave-one-out median is only trustworthy when bad readings make up at most a quarter of the remaining set, and a 2/5 contamination rate is already past that line.

The corrected variant — stated plainly, this rule was written after seeing the results and does not inherit the preregistration — is iterative peeling: rank by absolute deviation against the same 10% line, remove only the single worst-deviating scale, recompute the deviations among the survivors, and repeat until nothing crosses the line (always keeping at least two scales). On both RAW pools it peels exactly 1.0 and then 0.8 and stops, with the surviving three frames back within ±3% of each other; the morphology pair is never touched. The iterative rule's RAW references, 4420.0 and 3925.0, track the single-frame s=0.5 scheme (4420.0, 3968.0) almost reading for reading on the healthy band (healthy MAE 0.60% and 0.09%). But this rule so far has evidence from exactly two pools and one contamination shape; a contamination majority would break it too. It is a candidate fix, not a validated prescription.

### 3.3 Calibrating at s=0.8 only: RAW's deployment error shifts up by 39 to 72 points

| Pool | Estimator | (a) s=0.5 healthy bias | (b) s=0.8 healthy bias | (b) main-band BAD |
|---|---|---|---|---|
| V1 | BLINDRAW | −0.08% | +38.46% | 7/7 |
| V2 | BLINDRAW | −0.55% | +71.54% | 7/7 |
| V1 | BLIND7 | +0.14% | −0.68% | 0/7 |
| V2 | BLIND7 | −0.53% | −0.94% | 0/7 |
| V1 | BLIND3 | +0.08% | −0.76% | 0/7 |
| V2 | BLIND3 | −0.55% | −1.05% | 0/7 |

The propagation is pure algebra. A reference that is 47.9% too small relative to scheme (a) (2301.6 against 4420.0 in V1) inflates every scale's ŝ by the same factor, sqrt(4420.0/2301.6) − 1 ≈ 38.6%; carried to the healthy-band mean, bias_b = sqrt(ref_a/ref_b) × (1 + bias_a) − 1 gives +38.5% and +71.5% for the two pools, matching the measured healthy biases of +38.46% and +71.54% to the last digit. (V2's denominators, stated once to avoid confusion: the reference is 66.4% below scheme (a)'s and the algebraic inflation is 72.5%; the −66.0% in section 3.1 is the deviation against the median of the other four scales — two different denominators, not one number written two ways.) Under scheme (b), RAW is BAD at all seven main-band scales — not one bad scale, but the entire error curve translated out of the usable region. The contamination also leaks into the three-estimator median: in V2, MED3 under scheme (b) picks up 4 BAD scales on the main band (its healthy band stays fine), because on the failure band MED3's median identity sits on the RAW vote, per the identity accounting in the 2026-11-26 installment. The morphology pair, under the same scheme, moves by less than one point. The hard conclusion: calibration-scale validity is estimator-dependent. The same calibration photograph is safe for a morphology pipeline and must be fragmentation-screened before RAW may use it.

### 3.4 The median resists contamination; the mean does not

Scheme (c), the median of all five implied references, gives RAW references of 4329.0 and 3912.4 — within −2.1% and −1.4% of the single-frame s=0.5 scheme, with healthy biases of +0.96% and +0.15% and zero main-band BAD scales. With two of five readings bad, the median lands on the third reading, a good frame; that is textbook median behavior at 40% contamination, one frame short of its 50% breakdown point. The mean, computed after the fact as an extra contrast outside the four preregistered schemes, fails completely: RAW's reference is dragged down 26.0% and 30.0%, healthy biases land at +16.16% and +18.86%, and the main band is again 7/7 BAD. Any workflow that averages several calibration frames is worse than the single s=0.5 frame it was meant to improve on — in this data the gap between median and mean composition is the gap between 0/7 and 7/7 BAD scales.

## 4. Analysis and trade-offs

Scoring the six preregistered predictions:

- P1, full hit. RAW's s=1.0 implied-reference deviation is −80.4% and −80.9%, far past the preregistered −40% line, and flagged in both pools.
- P2, miss. I bet the s=0.8 deviation would land between −45% and −20%; the measurements are −47.4% and −66.0%, both deeper than the band's floor. My error was converting the 2026-11-26 ŝ reading of about −20% into area terms using only the shallower pool's depth; V2's transition band is far deeper (ŝ −40.1%). The direction and the detectability hold; the magnitude band was written too narrow.
- P3, full hit. BLIND7 and BLIND3 keep all five deviations inside ±6% (the worst measured is −3.1%), with zero flags.
- P4, miss. I bet RAW's three good frames would draw no false flags and the total would be exactly 4; the frozen rule produced 10 flags with 6 false ones, for the structural reason in section 3.2. The iterative variant achieves exactly 4 flags with none false, after the fact — a rewritten rule cannot retroactively score the preregistered one.
- P5, full hit. Under the s=0.8-only scheme, RAW's bias shifts by 38.5 and 72.1 points (the line was 15); the morphology pair shifts by less than 1 point each (the line was 3).
- P6, full hit. The five-frame median's RAW reference differs from the s=0.5 single frame by −2.1% and −1.4% (line: within 5%); the mean sits 26.0% and 30.0% below it (line: at least 8% below).

Three conclusions for deployment. First, make multi-scale calibration the default: five known-distance frames cost five photographs and buy bad-frame detectability — but the validation rule must be of a form whose reference set tolerates contamination, such as iterative peeling; a naive leave-one-out median kills the good frames first at this contamination rate. Second, keep RAW away from calibration at 0.8 and above: its fragmentation band starts at 0.8 and its depth varies with the scene, while 0.65 and below were clean in both pools here; the morphology estimators carry no such restriction. Third, compose multiple calibration readings with a median, or a median after rejection — never a mean; in this run the mean scores exactly as badly as using a known-bad frame alone (7/7 BAD), and it has no place in the procedure.

## 5. Limitations and open questions

First, the iterative peeling rule is a post-hoc correction, validated only on this run's two pools and one contamination shape (RAW fragmenting at the high scales). Its behavior when bad frames are the majority, or when contamination pushes readings upward instead of down, is unmeasured; it needs its own preregistered re-test before adoption. Second, the s=0.8 transition band's depth differs almost twofold between pools (ŝ −21.3% versus −40.1%), and this run does not isolate which scene property drives the depth — that is exactly what pool item 36 (the RAW fragmentation transition band's width) is queued to measure, and this run adds two depth anchors for it. Third, five calibration scales assume a site where five known distances are available; how much validation power survives with only three frames (say 0.65, 0.5, 0.4) is unmeasured. Fourth, the healthy band has only three scales and there are only two pools, so no ranking claims are made on small differences such as the median scheme's −2.1% versus −1.4% pool gap. Fifth, everything here is stated for this simulator's profile: real fields offer more fragmentation modes and more calibration-contamination sources, and the rules must be re-validated under the same preregistration discipline rather than carried over.

## 6. References

- This run's preregistration: data/2026-11-27-multitier-calibration-prereg.md (frozen before the run; calibration scales, the frozen cross-check rule, and P1–P6).
- This run's raw data: data/2026-11-27-multitier-calibration-bench.json (pooled upper-cluster medians and counts at 15 scales for both pools); summary: data/2026-11-27-multitier-calibration-posthoc.json (implied references, frozen-rule and iterative flags, and the band summaries for the four schemes plus the mean; the iterative rule and the mean are marked post-hoc in the file); bench code: data/2026-11-27-multitier-calibration-bench.py and data/2026-11-27-multitier-calibration-posthoc.py.
- Predecessors: 2026-11-26, "Recalibrating All Three Estimators" (single-scale s=0.5 full recalibration and RAW's s=0.8 transition band); 2026-11-13, "Four Calibration Frames Recover Most of the Transfer Bias" (the original s=0.5-only rule and why s=1.0 was banned); 2026-10-25, "Can You Trust an Estimated s?" (the original references 3806.0, 3740.0, 3718.5 and RAW's fragmentation reading at s=1.0).
- Generator and detector source: the Bloom-Counter repository, simulator/generate.py and detector/color_segmentation.py.

---

Author: Guangyi Zhao. The experiment design, bench code, and data in this article are the author's own clean-room work, produced with a self-built simulator; no client data or third-party restricted material is involved.
