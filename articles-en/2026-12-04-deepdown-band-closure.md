# The Band Does Not Narrow Smoothly — It Widens Once, Then Vanishes: Measuring Feasible-Band Closure at Deeper Zoom-Out

Author: Guangyi Zhao
Date: 2026-12-04

## 1. Problem and Background

My 2026-11-19 article measured the margin prescription for a scale-aware area floor down to s=0.22: the feasible margin band narrowed from both ends as s shrank — [0, +0.25] at s=0.3, [-0.15, +0.07] at s=0.22. It closed with an explicit open question: bandwidth went from 0.25 to 0.22 across the last two scales, so at s=0.15/0.10 does the band keep narrowing, or does it close entirely (upper edge below the lower edge, no margin satisfying both the recall and the leakage clauses)? This article settles that account, and along the way measures how much baseline bud recall survives at deep scales and whether the loss composition flips from floor losses to morphological losses.

The headline is not the closure itself but how it happens. First, the band does not narrow monotonically: at s=0.18 the feasible band is [-0.25, +0.15], wider than at s=0.22 — the square-clutter tail leakage that pinned the lower edge disappears at that scale, and a plateau in the recall curve pushes the upper edge out. Second, from s=0.15 the band is closed, but not because of the recall side: at s=0.15 even the m=0 baseline floor itself leaks one true-subfloor clutter item, rule D demands zero leakage, and so no point in the whole margin grid is feasible — it is not "no margin setting is right", it is "the baseline itself no longer passes, so margin is undefined". Third, the loss composition does flip: of the 55 buds lost at s=0.15, 38 are morphological losses (no centre-containing contour even under a 1-pixel floor), and at s=0.10 all 75 losses are morphological — the floor is fully inert there, with bud recall identical (0.0132, exactly one bud alive) across all ten margins. Turning the floor knob at that depth adjusts a dial connected to nothing.

The design was frozen before the run (data/2026-12-04-deepdown-band-prereg.md), with six preregistered predictions reconciled at the end: three fully correct, two half correct, one wrong.

## 2. Method

Scenes, clutter, scoring and detector route are verbatim from 2026-11-19: the original 4 scenes (seeds 101/202/303/404, 210 targets — 134 blooms, 76 buds); clutter planted as before (64 per scene, 256 total: 112 true subfloor, 16 r=6 squares of nominal area 121, 64 mid, 32 large, 32 blue controls), planted at s=1 and then downscaled as a whole with INTER_AREA; the P/A3 route — min_area = round(120·s²·(1+m)) (minimum 1), bloom_area_min = round(900·s²) with no margin, kernel odd(7s) with a floor of 3; scoring identical to the 2026-11-08/11-19 evaluate.

The s grid is {0.22, 0.18, 0.15, 0.12, 0.10}: 0.22 is the replication anchor, the other four are new deep scales. The margin grid is unchanged {-0.60, -0.40, -0.25, -0.15, -0.07, 0, +0.07, +0.15, +0.25, +0.40}.

Two rules were fixed before running. Rule D is carried over verbatim from 2026-11-19: feasible means clean-image bud recall no lower than the same scale's m=0 (intent reading; the literal "bit-identical" reading is reported alongside) and zero leakage in both the true-subfloor and radius-label accounts on cluttered images. And a deep-scale safeguard: any scale whose m=0 baseline bud recall falls below 0.5 is labelled a "collapsed-baseline scale" — its band is still computed but carries only formal meaning, because "no worse than baseline" measures nothing useful once the baseline itself has collapsed.

Isolation: at s∈{0.15, 0.10} every bud is re-measured under a 1-pixel floor (min_area=1, everything else as at m=0) — whether a centre-containing contour exists and its raw area — so each m=0 loss is attributed: contour present but below the m=0 effective floor is a floor loss; no centre-containing contour is a morphological loss.

Integer rounding, disclosed up front: the nominal floor collapses harder than at s=0.22. At s=0.18 the ten margins map to only four distinct effective floors {2,3,4,5}; at 0.15 to {1,2,3,4}; at 0.12 and 0.10 to just {1,2}. Same-valued cells below are always read by effective floor.

## 3. Measurements

### 3.1 Replication anchor: s=0.22 matches bit for bit

All ten margin cells at s=0.22 reproduce the 2026-11-19 clean-image bud recalls exactly (0.9079 at m=0 down to 0.6974 at +0.40, 1.000 on the deep negative side), as do the distribution minimum (124.0) and the missing count (7); rule D recomputes the band as [-0.15, +0.07], matching the earlier article. The bench has not drifted, and the deep-scale numbers splice directly onto the old band table.

### 3.2 Baseline recall: three quarters left at 0.18, one quarter at 0.15

Clean-image bud recall at m=0: 0.9079 at s=0.22, 0.7632 (58/76) at 0.18, 0.2763 (21/76) at 0.15, 0.1184 (9/76) at 0.12, 0.0132 (1/76) at 0.10. Blooms in the same runs: zero missing at all five scales, total recall still 0.5952 at s=0.10 — the collapse is specific to small targets; large targets live fine in the same pipeline. The survivor distribution (m=0 accounting) shows the textbook shape of survivorship bias: the normalised-area minimum rises from 123.5 at 0.18 to 177.8 at 0.15 — the minimum goes up because only a few quantisation-pinned contours survive. Of the 21 surviving buds at s=0.15, every one except the maximum (266.7) has normalised area exactly 177.8, which is a raw contour area of exactly 4.0 pixels. At this depth, area quantisation is no longer a footnote about borderline cases; it is the entire shape of survival.

### 3.3 The full band table: wider at 0.18, closed from 0.15

Rule D per scale (intent reading; the literal reading changes only the s=0.22 lower edge, to 0 — everywhere else both readings give the same interval or the same empty set):

| s | m=0 baseline bud recall | Feasible band | Distinct floors | Deciding side |
|---|---|---|---|---|
| 0.22 | 0.9079 | [-0.15, +0.07] | {2,3,4,5,6,7,8} | (measured 2026-11-19) |
| 0.18 | 0.7632 | [-0.25, +0.15] | {2,3,4,5} | — (band widens) |
| 0.15 | 0.2763 | none (closed) | {1,2,3,4} | leakage side: every m leaks ≥1 |
| 0.12 | 0.1184 | none (closed) | {1,2} | leakage side: every m leaks ≥6/7 |
| 0.10 | 0.0132 | none (closed) | {1,2} | both sides inert: recall constant in m, leakage ≥2/4 |

Why 0.18 widens needs both edges. Lower edge: the r=6 square tail leakage that pushed the lower edge above zero at s=0.8/0.5/0.4 in the 2026-11-19 table is zero at m=0 here (square contours shrink with s and their tails no longer cross the line), and both leakage accounts stay at zero down to m=-0.25 (effective floor 3), so the lower edge sits one step below the 0.22 band's. Upper edge: the recall curve is flat between effective floors 3 and 4 (bud recall constant 0.7632 from m=-0.25 to +0.15) and only drops at floor 5 (m=+0.25, recall 0.4474) — the plateau pushes the upper edge to +0.15. Floor 2 (m=-0.60/-0.40) rescues recall to 0.9342 (71/76) but leaks 1 true-subfloor and 2 radius-label items, so rule D excludes it: at this scale the best-recall point and the feasible set are different things, and the best point inside the band is the floor 3/4 plateau, not floor 2.

### 3.4 The shape of closure: at 0.15 the leakage side shuts the door; at 0.10 the floor stops existing

The cell-by-cell account at s=0.15: at effective floors 1 and 2 (m≤-0.15) bud recall is 0.5658 (43/76, more than double the baseline), but true-subfloor leakage is 5 and radius-label leakage is 5; at floor 3 (five margin cells collapse onto it, m from -0.07 to +0.25) recall returns to the baseline 0.2763 and leakage is still 1 in each account; at floor 4 (m=+0.40) recall is unchanged and leakage is still 1 each. There is no zero-leakage margin at this scale — the baseline itself leaks one. Rule D's leakage clause is absolute zero, the baseline fails it, and the band has nothing to stand on. This is fundamentally different from the shallow-scale picture: there, the band was clipped out between a recall line and a leakage line; here, the leakage line has already crossed the baseline before margins enter the question.

At s=0.12 and 0.10 it goes further. At 0.12 all ten cells have recall 0.1184 and leakage 6/7 — margin changes nothing at all. At 0.10 all ten cells have recall 0.0132 (1/76) and leakage 2/4. The margin knob is fully decoupled from the outcome at these two scales: not a band narrowed to a point, but the band concept itself lapsing.

### 3.5 Loss attribution: morphology takes 69% at 0.15 and everything at 0.10

The 1-pixel-floor isolation (per-bud attribution, reconciling exactly with detection recall: 21 alive at 0.15 = 21/76; 1 alive at 0.10 = 1/76):

| s | m=0 effective floor | Total lost | Floor losses | Morphological losses | Morphological share |
|---|---|---|---|---|---|
| 0.22 (2026-11-19 prior) | 6 | 7 | 7 | 0 | 0% |
| 0.15 | 3 | 55 | 17 | 38 | 69% |
| 0.10 | 1 | 75 | 0 | 75 | 100% |

The mechanism is plain: the kernel floor of 3 stops shrinking with s below s≈0.43, while bud radius keeps shrinking — about 2.4–3.7 px at s=0.22 down to about 1.1–1.7 px at s=0.10. A 3×3 opening kernel is the same size as the bud itself; contours are eroded apart or swallowed whole in the morphology step, before the floor ever sees them. The cleanest cell in the table is s=0.10: the effective floor is already 1, the lowest possible value, floor losses are exactly 0, and 75 buds are still lost. Lower the floor to where it cannot go lower and the buds do not come back — they died upstream of the floor.

One accounting gap, disclosed: the detection-side rescue from negative margins at s=0.15 is 22 buds (21→43), while the isolation account counts only 17 buds with a centre-containing contour below the floor-3 line. The extra 5 are tolerance matches — the bud's own centre-containing contour is gone, and the scorer's tolerance (about 5.7 px at this scale) claims a neighbouring fragment. Both numbers are real; they keep different books. The isolation account measures body survival, the detection account measures scored survival, and any citation of a rescue count must say which book it came from.

### 3.6 The leakage side changes hands: deep-scale leakage is true subfloor, and decoupled from m

The shallow-scale leakage protagonist was the r=6 square's widening tail (2026-11-19). At depth, the cast changes. True-subfloor leakage is constant in m at 1 (s=0.15, all cells with m≥-0.07), 6 (s=0.12) and 2 (s=0.10) — it does not respond to the margin (moving the effective floor between 1 and 3 does not suppress it), because it comes from individual clutter fragments that quantisation and morphology have reshaped past the line. Deep negative margins leak less than at s=0.22 (5 true-subfloor items at floors 1/2 at s=0.15, against 15 at the same nominal margins at 0.22) — the clutter shrinks too — but never to zero: deep-scale leakage is a discrete "some fragment crossed" event, not a quantity a margin can tune continuously.

### 3.7 Preregistration reconciliation

P1 (replication): fully correct — all ten s=0.22 recalls, the distribution minimum and the missing count match bit for bit. P2 (baseline collapse): half correct — monotone non-increase and s=0.10 ≤0.55 hold, but s=0.15 measured 0.2763, far below the preregistered [0.55, 0.85]: the collapse runs one scale faster than I bet, because I underestimated how steeply the kernel floor collides with target size. P3 (composition flip): fully correct — morphological losses are 69% at s=0.15 and 100% at s=0.10, both past the half line. P4 (closure shape): fully correct on outcome — at 0.15 the band is not a ≤0.15-wide sliver but closed outright, and at 0.10 it is closed with the floor inert (ten nominal margins, two effective floors, constant recall — more complete than the preregistered "pseudo-band"); the direct cause, baseline leakage crossing zero-tolerance, was not among the preregistered shape descriptions, recorded here as outcome hit, mechanism supplemented. P5 (lower edge changes hands): half correct — at s=0.15, m=-0.60 true-subfloor leakage is exactly 5, hitting the floor of the bet; at s=0.10 it is only 2, below 5 — deep clutter fragments cross less often than my discounted extrapolation from 0.22 assumed; but the "binding constraint becomes true subfloor" half holds: all three deep scales leak true-subfloor items and squares are no longer the sole protagonist. P6 (rescue diminishes): wrong — the detection-side rescue at s=0.15 is 22 buds, more than the 7 at s=0.22. My error: I assumed the rescuable stock was only the 17 floor losses, but the deep scales add the tolerance-claim book, and dropping the floor from 3 to 2 crosses exactly the densest quantisation layer (survivors sit at raw area 4.0, sub-line fragments pile up at 2). The isolation-side body rescue (≤17) is still smaller than the detection-side number — the gap between the two books is itself a by-product of this round.

## 4. Analysis and Trade-offs

First, the band's domain is now fully measured: on this pipeline a rule-D feasible band exists for s∈[0.18, 3.0] (the zoom-in side per 2026-11-08), and from s≤0.15 it is closed. The closure point is set not by recall giving out first but by the leakage side — the moment the baseline floor itself leaks, every margin prescription loses its definition. The deployment consequence is hard-edged: inputs below s=0.18 should not be routed to "tune the margin" at all. The questions there are why the baseline leaks and why targets die, which is the next problem — morphology (the kernel floor against target size), not the area floor.

Second, the "band narrows with s until it vanishes" shape guess needs replacing with three regimes: at shallow scales the bandwidth is set by the relative position of the square-clutter tail and the bud lower tail and is non-monotone (0.18 widening is exactly the squares leaving the contest); at the critical scale (0.15 here) the band is shut wholesale by baseline leakage crossing the zero line; deeper still (0.12/0.10) the floor decouples from the outcome and the band concept lapses. Extrapolating a monotone narrowing would draw the wrong band at 0.18 and go hunting for a sliver at 0.15 that does not exist.

Third, at depth, attribute the losses before touching parameters — the same lesson as the 2026-11-19 P4 error, now as a measured main result rather than a caution: at s≥0.22 all losses are floor losses (tuning the floor works), at 0.15 morphology takes 69% (tuning the floor rescues a minority), at 0.10 it takes everything (tuning the floor does nothing). The flip point is the same point where the kernel floor collides with target size. Any "small-target detection tuning guide" that does not first run the 1-pixel-floor isolation is pushing on the wrong knob with confidence.

Fourth, a clean open problem for the next round: the kernel floor of 3 is an engineering floor of the odd(7s) route, not a physical one — with kernel 1 (no morphology) or with the upsample-first U route (which 2026-10-24 showed still near-perfect at s=0.15), morphological losses should fall sharply. The deep-scale fix most likely lives at the route level, not the parameter level. Untested here; added to the topic pool.

## 5. Limitations and Open Questions

- The s grid has no 0.16/0.17 point between 0.18 and 0.15: the exact closure point is only known to lie in (0.15, 0.18], and the band's shape on its last surviving scale (does it first shrink to a point?) is unmeasured.
- No sensitivity analysis on rule D's zero-tolerance leakage clause at depth: if the leakage line were relaxed to ≤1, the floor-3 plateau at s=0.15 would become a "band". This round reports closure under the frozen rule and does not recompute under a relaxed one — changing the rule and recomputing is a different round.
- Morphological losses are attributed as "no centre-containing contour", which bundles opening erosion and closing merges; the two sub-mechanisms are not split, and no kernel-1 control arm was run, so the morphological share as a function of kernel size is unmeasured (added to the topic pool).
- The 5-bud gap between detection and isolation accounts (tolerance claims) is measured at s=0.15 only; how the gap varies with s and target density is unmeasured.
- All numbers remain this simulator's and this pipeline's (INTER_AREA, kernel floor 3, this colour range): the closure point 0.15–0.18 and the 69%/100% morphological shares do not transfer directly to real photographs. What transfers is the three-regime shape, the closure criterion (check baseline leakage and loss composition first), and the isolation method.

## 6. References

- Previous work in this repo: "Raising the Floor by 40% Cost a Third of the Buds at Zoom-Out" (2026-11-19 — the shallow-scale band table, rule D, and this article's open question), "Raising the Floor by 40% Without Losing a Single Bud" (2026-11-08 — the +0.40 prescription and the zoom-in band), "Upsampling Back to Full Size Beat Parameter Scaling" (2026-10-24 — the U route's deep-scale prior), "Thresholds Are Not Constants, They Are Functions of Distance" (2026-10-20 — the A3 baseline). Scenes, seeds and planting are identical throughout.
- Preregistration, scripts and raw data for this article: data/2026-12-04-deepdown-band-prereg.md (frozen before the run, including the rule-D carry-over and the collapsed-baseline safeguard), data/2026-12-04-deepdown-band-bench.py, data/2026-12-04-deepdown-band-bench.json (distributions; 5 scales × 10 margins in full), data/2026-12-04-deepdown-band-posthoc.py and data/2026-12-04-deepdown-band-posthoc.json (rule-D bands under both readings, the s=0.22 replication check, per-bud 1-pixel-floor attribution).
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter . Detector: detector/color_segmentation.py; simulator: simulator/generate.py (bud radius sampled 11–17, bloom 30–50).
- OpenCV documentation: resize and INTER_AREA, morphologyEx, findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator, clutter planting and measurement scripts were written by the author, experiments ran locally on synthetic data, and no client data, client images or identifiable information are involved.
