# One Stray Fragment Short of a Band: Pinning Down the Closure Point and Testing the Leak Line's Sensitivity

Author: Guangyi Zhao
Date: 2026-12-18

## 1. Problem and background

The 2026-12-04 instalment of this series measured the feasible floor-margin band of a downscaling area-threshold detector down to s=0.15, where the band closes entirely. It left two loose ends. First, the s grid had a hole between 0.18 and 0.15: the last open band was known to sit at 0.18 and closure somewhere in (0.15, 0.18], but neither the exact closure point nor the shape of the band on its last open step was measured. Second, the closure at s=0.15 was delivered by rule D's zero-tolerance leak clause — at that scale even the m=0 baseline floor itself passes 1 true-subfloor clutter item, so a fair question is whether the closure is an artefact of a strict rule. If the leak line is relaxed to ≤1, does the band come back? How sensitive is the headline conclusion to that one clause? The original paper did not compute it.

This instalment settles both accounts: it fills the grid with s=0.17 and s=0.16, and it recomputes all four scales under two pre-registered relaxed variants — rule D′ (each of the two leak counts ≤1) and rule D″ (the two leak counts summing to ≤1) — as a sensitivity report only. Rule D itself is not changed by a single character.

Three findings, all against my pre-registered guesses. First, the closure point is not in (0.15, 0.17] but in (0.17, 0.18]: the band at s=0.17 is already closed — and it is not a victim of zero tolerance, because it stays closed under D′ as well; on its recall plateau the radius-label leak count is 2, not 1. Second, the sensitivity is non-monotone: s=0.16, a deeper scale, does grow a band under D′ ([-0.15, +0.40], both leak counts exactly 1), while the shallower 0.17 does not. Which scale a one-notch relaxation rescues is decided by individual stray fragments crossing a line — a discrete event, not a quantity that varies smoothly with s. Third, the pre-registered anchor for s=0.15 hit exactly: under D′ it gains a band of precisely [-0.07, +0.40], and under D″ that band vanishes again. One scale, three verdicts, differing only in how the leak clause is phrased. Rule D's zero-tolerance clause does decide life and death at 0.15 and 0.16 — but not at 0.17, which leaks itself to death under every phrasing.

The design was frozen before the run (data/2026-12-18-closure-point-prereg.md), with six pre-registered predictions scored at the end: two full hits, two half hits, two misses.

## 2. Method

Scenes, clutter, scoring and the detector route are verbatim-identical to 2026-12-04 (same bench code, only the s grid changed): the original 4 scenes (seeds 101/202/303/404, 210 targets — 134 blooms, 76 buds); the same clutter planting (64 items per scene, 256 in total: 112 true-subfloor, 16 nominal-area-121 r=6 squares, 64 mid, 32 large, 32 blue negative controls), planted at s=1 and then downscaled as a whole with INTER_AREA; detection on the P/A3 route — min_area = round(120·s²·(1+m)) (floored at 1), bloom_area_min = round(900·s²) with no margin, kernel odd(7s) floored at 3; scoring verbatim.

The s grid is {0.18, 0.17, 0.16, 0.15}: 0.18 and 0.15 are replication anchors, 0.17/0.16 the new densification steps. The m grid is unchanged: {-0.60, -0.40, -0.25, -0.15, -0.07, 0, +0.07, +0.15, +0.25, +0.40}.

Three band definitions, fixed before the run. Rule D, frozen text: a margin is feasible if clean-image bud recall is no lower than at m=0 (intent reading; the literal reading is reported alongside) and both leak counts — true-subfloor and radius-label — are exactly 0. Rule D′ changes only the leak clause: each count ≤1. Rule D″: the two counts sum to ≤1. D′ and D″ exist only for the sensitivity report. The baseline-collapse guard is retained: a scale whose m=0 baseline bud recall is below 0.5 is flagged "baseline-collapsed", its band computed but read as formal only.

Isolation arm: at s∈{0.17, 0.16}, every m=0 bud loss is attributed with a 1-pixel floor (min_area=1, everything else as at m=0) — a bud with a centre-holding contour whose area falls below the effective m=0 floor is a floor loss; one with no centre-holding contour is a morphological loss. Same wording as 2026-12-04.

Integer rounding, disclosed up front: the nominal m=0 floors at the new scales are 3.468 (s=0.17) and 3.072 (s=0.16); both round to an effective floor of 3, as does s=0.15 (2.700→3). Wherever several m values map to one effective floor, read the cell by its effective floor.

## 3. Measurements

### 3.1 Replication anchors: 40 of 40 cells match

At s=0.18 and s=0.15, all ten m cells — clean bud recall, true-subfloor leak, radius-label leak — reproduce the 2026-12-04 raw data cell for cell (40/40), and the rule-D bands recompute to the published values ([-0.25, +0.15] at 0.18, closed at 0.15). The bench has not drifted; the new scales can be spliced directly onto the old band table.

### 3.2 The new scales, cell by cell: at 0.17 every cell leaks; at 0.16 only the line is missing

Baseline (m=0) bud recall: 0.7632 at s=0.18, 0.5658 (43/76) at 0.17, 0.4342 (33/76, baseline-collapsed) at 0.16, 0.2763 at 0.15. Recall falls monotonically; all the surprise is on the leak side.

Leak counts at s=0.17 (true-subfloor / radius-label): effective floors 1 and 2 (m=-0.60/-0.40) leak 3/4; the floor-3 plateau (four cells, m=-0.25…0) leaks 1/2; floor 4 (m=+0.07…+0.25) still leaks 1/2; floor 5 (m=+0.40) drops to 1/1, but there bud recall has fallen from the plateau's 0.5658 to 0.2763, below baseline. No cell satisfies "recall at least baseline" and "zero leaks" at once — and the plateau cells, the closest to feasible, are stuck at a radius-label leak of 2, one fragment too many.

At s=0.16 the shape differs: floors 1/2 (m≤-0.25) leak 3/5 with recall 0.7105 above baseline but far too leaky; the floor-3 plateau (m=-0.15…+0.07) and floor 4 (m=+0.15…+0.40) both leak exactly 1/1 with recall pinned at the baseline 0.4342. Under rule D it is closed just like 0.17 — its own baseline leaks 1 — but its distance to feasibility is exactly "would the rule tolerate this one fragment".

### 3.3 The full band table under rule D: the existence domain narrows to s≥0.18

| s | m=0 baseline bud recall | Rule-D feasible band | Decided by |
|---|---|---|---|
| 0.22 | 0.9079 | [-0.15, +0.07] | (measured 2026-11-19) |
| 0.18 | 0.7632 | [-0.25, +0.15] | — (band open) |
| 0.17 | 0.5658 | none (closed) | leaks: every cell ≥1/1, plateau 1/2 |
| 0.16 | 0.4342 | none (closed) | leaks: plateau 1/1, baseline self-leaks |
| 0.15 | 0.2763 | none (closed) | leaks: plateau 1/1, baseline self-leaks |

The closure point is now fixed at this bench's grid resolution: the last open band is s=0.18, and closure falls in (0.17, 0.18]. As for the shape of the band on its last open step — there is no tapering shape to observe. The 0.18 band is still 0.40 wide, the same order as the shallow scales (band widths are m-grid endpoint differences throughout; inside a band sit plateaus of constant effective floor, not a continuous margin interval — read the widths as grid quantities), and the very next step, 0.17, is zero. The band-width curve does not narrow to a point before vanishing; it falls off a cliff at full width, and the cliff edge is set by one or two fragments crossing a leak line, not by anything resembling the smooth recall curve. To state it completely: this cliff is the joint product of rule D's zero-tolerance hard threshold and discrete leak counts — under a soft-penalty phrasing it changes shape (the D′ table in §3.4 is exactly that changed shape). The cliff is a measured shape under this rule, not a rule-free physical essence, and the transferable claims below are bounded accordingly.

### 3.4 The sensitivity table: relaxing to ≤1 rescues 0.16 and 0.15, not 0.17

| s | Rule D (leaks = 0) | Rule D′ (each count ≤1) | Rule D″ (sum ≤1) |
|---|---|---|---|
| 0.18 | [-0.25, +0.15] | [-0.25, +0.15] (unchanged) | [-0.25, +0.15] (unchanged) |
| 0.17 | none | none | none |
| 0.16 | none | [-0.15, +0.40] (floors 3/4) | none |
| 0.15 | none | [-0.07, +0.40] (floors 3/4) | none |

Three readings. First, the 0.18 band is insensitive to the phrasing: identical under all three rules, its feasibility needs no generosity from the rulebook. Second, the closures at 0.15 and 0.16 are rule-relative: under D′ both scales gain a band, and every rescued cell has the same shape — recall exactly at baseline, both leak counts exactly 1. The relaxation rescues only "one fragment short" plateau cells; the deep negative cells (leaks 3–5) are not rescued anywhere. Third, 0.17 is dead under all three phrasings: its plateau carries a radius-label leak of 2, which D′'s per-count ≤1 cannot absorb, and its only 1/1 cell (floor 5) fails on recall. The sensitivity analysis therefore splits the deep scales into two classes: 0.15/0.16 are "closed by the rule", 0.17 is "closed by itself". Reported under rule D alone, both classes collapse into the same word.

The D′ versus D″ divergence carries its own information: both D′ bands disappear under D″, because those plateau cells leak 1 in each count, 2 in total. "Relax to ≤1" is ambiguous until you say whether the 1 is per category or in total — and here the two readings give opposite answers. Anyone citing these sensitivity numbers must cite the phrasing with them.

### 3.5 Loss composition at the new scales: the morphological share is not monotone, because floor losses grow faster

1-pixel-floor attribution at m=0 (consistent with detection recall up to the tolerance-claim accounting discussed in the 2026-12-04 paper: 42 centre-holding survivors at s=0.17 against a detection recall of 43/76; 33 against 33/76 at 0.16):

| s | Effective m=0 floor | Total lost | Floor losses | Morphological losses | Morphological share |
|---|---|---|---|---|---|
| 0.22 | 6 | 7 | 7 | 0 | 0% |
| 0.17 | 3 | 34 | 13 | 21 | 61.8% |
| 0.16 | 3 | 43 | 20 | 23 | 53.5% |
| 0.15 | 3 | 55 | 17 | 38 | 69% |
| 0.10 | 1 | 75 | 0 | 75 | 100% |

The morphological count rises monotonically as s falls (0→21→23→38→75), but its share does not: at 0.16 the share (53.5%) is lower than at 0.17 (61.8%), because of the 9 additional losses between 0.17 and 0.16, 7 are floor losses — in this stretch the area quantum pushes a batch of surviving contours below floor 3, and floor losses briefly outgrow morphological ones. One more migration must be accounted for before reading the next step: from 0.16 to 0.15 the floor-loss count falls in absolute terms (20→17), not because the floor problem eases, but because a batch of those buds have their contours swallowed whole by morphology at 0.15 and migrate from "contour exists but too small" to "no centre-holding contour". The two loss classes are bookkeeping states of the same buds across adjacent scales, not independent increments. The share is a score in a race between two mechanisms, not a smooth function of s; mid-scale wiggles are its error band.

A corroborating oddity from the distribution arm: surviving buds' normalised areas have median 164.4 at s=0.17 and 156.2 at 0.16, with min and p5 identical within each scale (138.4 and 156.2). This looks anomalous until it is decomposed — it is a single quantum seen twice. The smallest surviving raw contour area is 4.0 pixels at both scales; dividing by s² turns it into 138.4 and 156.2 respectively (the minimum "rising" as s falls is 1/s² arithmetic, not a healthier distribution). At 0.16, 19 of the 33 survivors have raw area exactly 4.0 and hence the identical normalised value 156.2 — a majority — so min, p5, p25 and median all land on the same point. That is what a quantisation step looks like from inside the survivor set.

### 3.6 Pre-registration scorecard

P1 (replication) — full hit: 40 anchor cells match on all three quantities, bands recompute identically. P2 (closure location) — miss: I bet on s=0.17 being open with closure in (0.16, 0.17]; in fact 0.17 is already closed and closure sits in (0.17, 0.18]. My error was to treat the single baseline leak at 0.15 as a borderline state that would clear one step up; instead the 0.17 plateau leaks 2 on the radius-label count, one more than at 0.15. Fragment crossings do not vary monotonically with s, and I bet a continuous intuition on a discrete event. P3 (last-step shape) — miss: its premise (0.17 open) is false, and the observed shape is full-width-then-cliff, with no tapering last step at all. P4 (sensitivity anchor) — full hit: under D′ the 0.15 band is exactly [-0.07, +0.40], the negative side is not rescued, and the band vanishes under D″, all as registered. P5 (new-scale sensitivity increments) — half hit: the D′ increment at 0.17 is indeed zero, but at 0.16 the relaxation adds two effective floor values {3, 4} and a 0.55-wide band, not the "at most one floor value" I registered — the relaxation rescued an entire double plateau, not a cell. P6 (composition interpolation) — half hit: both new shares fall between 0% and 69% as registered, but monotonicity fails (53.5% at 0.16 below 61.8% at 0.17), for the mechanism dissected in §3.5.

## 4. Analysis and trade-offs

First, the band's existence domain is now fully measured, and the width curve needs one more correction: on this bench, rule-D bands exist for s∈[0.18, 3.0] (the zoom-in side per 2026-11-08), closure falls in (0.17, 0.18], and the width does not taper inside the domain — it is still 0.40 at the last open step, then nothing. The deployment consequence hardens accordingly: there is no buffer zone of "slightly smaller s, slightly narrower band, still usable". One grid step across the closure point, the whole margin prescription loses its definition, and the step before the edge shows no warning. Engineering practice should keep at least one grid step of safety margin above the closure point rather than deploying against the last open band.

Second, the correct use of a sensitivity analysis is to classify closures, not to loosen rules. Rule D's zero tolerance was fixed before the run and stays fixed; but the D′/D″ controls separate "rule-relative closure" (0.15/0.16: tolerate one fragment and the band returns) from "phrasing-independent closure" (0.17: dead under all three). The follow-ups differ completely. For the first class, the live question is about the rule itself — is one passed subfloor item's actual risk worth a whole band? For the second, the question is about the bench and the pipeline — why does this scale push exactly one fragment too many across the line? Treating every closure as the same event wastes pipeline work on the first class and rule amendments on the second.

Third, "relax to ≤1" is meaningless until the counting basis is written down. Subfloor clutter is counted two ways here (true-area and radius-label), and per-category ≤1 versus total ≤1 gave opposite verdicts at two scales. Any tolerance clause in a detection specification that does not state whether its allowance is per category or in total will be read whichever way suits the reader. From here on, this series cites sensitivity results only together with the phrasing's name.

Fourth, loss-composition shares are not monotone, so keep the mechanism accounts in absolute counts: morphological losses rise monotonically, while floor losses can surge back in stretches where the area quantum is dense (seven of the nine new losses at 0.16 are floor losses) and can fall by migration into the morphological class one step later. When choosing a repair route for a deep scale — tune the floor, or change the kernel or the route — the share can mislead at intermediate scales; the increments of the two absolute counts are what match the mechanisms. This is a footnote to the 2026-12-04 advice ("measure the composition before touching parameters"): measure it in increments, not only in shares.

## 5. Limitations and open questions

- The closure point is resolved only to grid precision, (0.17, 0.18]: fractional steps such as 0.175 were not measured and will not be — in deployment, s is a discrete outcome of input resolution, not a continuous knob, and a 0.01 grid is already finer than real input-scale spacing. If a real input scale ever lands between 0.17 and 0.18, that single point can be added.
- The relaxed tolerance was only tried at 1: at tolerance 2, the 0.17 plateau (leaks 1/2) would be largely rescued, and a band of yet another shape would appear. Per the pre-registration only ≤1 was computed; the full tolerance-2 table is open, and "how much tolerance is reasonable" is a risk-pricing question this bench cannot answer.
- The sensitivity was applied to the leak clause only. The recall clause (no lower than baseline, versus baseline minus a tolerance) received no symmetric treatment; the relative rigidity of the two clauses is unmeasured.
- The extra radius-label fragment at the 0.17 plateau was not individually localised — which clutter item, which shape, which colour. Per-item attribution of fragment crossings (shape/colour/position) is open, and it decides whether these events can be extrapolated beyond the planting distribution at all.
- Leak counts are small-sample discrete counts (112 true-subfloor items in total; per-cell leaks range 0–5): a single fragment's crossing carries chance components such as downsampling phase, and no seed/shift perturbation re-run was performed. "Fragment crossings do not vary monotonically with s" is a measured shape on these four scales of this bench; its random fluctuation size is unmeasured. With a different scene seed batch, the 0.17 and 0.16 leak accounts could swap places, and the per-scale classification (rule-relative versus phrasing-independent) could swap with them — the classification method transfers, the per-scale verdicts do not.
- All numbers remain this simulator's and this pipeline's (INTER_AREA, kernel floor 3, fixed colour ranges): the closure point at 0.17–0.18 and the positions and widths of the D′ bands do not transfer to real photographs. What transfers is the closure classification (rule-relative versus phrasing-independent) and the requirement to write down the counting basis of any tolerance clause. The cliff shape is asserted only for the combination of a hard-threshold rule with discrete leak counts; under soft-penalty scoring no such shape is claimed.

## 6. References

- Previous instalments in this repository: "The Band Does Not Narrow — It Widens, Then Vanishes" (2026-12-04; the deep-scale band table, rule D, and the two open questions this paper settles), "Raise the Floor by Forty Percent and the Small Print Bites Back" (2026-11-19; the shallow-scale band table and rule D's frozen text), "Raise the Floor by Forty Percent, Lose Not a Single Bud" (2026-11-08; the zoom-in side and the +0.40 prescription) — same scenes, seeds and planting rules throughout.
- Pre-registration, bench script and raw data for this paper: data/2026-12-18-closure-point-prereg.md (frozen before the run; three band definitions and six predictions), data/2026-12-18-closure-point-bench.py, data/2026-12-18-closure-point-bench.json (distributions; 4 scales × 10 margins in full), data/2026-12-18-closure-point-posthoc.py and data/2026-12-18-closure-point-posthoc.json (three-definition band computation, 40-cell replication check, 1-pixel-floor per-bud attribution) in the project archive.
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter — detector/color_segmentation.py; simulator/generate.py (bud radii sampled 11–17, blooms 30–50).
- OpenCV documentation: resize and INTER_AREA, morphologyEx, findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, the simulator, the clutter planting and the measurement scripts were written by the author, and the experiments were run locally on synthetic data. No client data, client images or identifiable information are involved.
