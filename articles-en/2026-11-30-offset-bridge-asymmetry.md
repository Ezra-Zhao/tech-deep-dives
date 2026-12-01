# When the Bridge Disc Slides Off-Centre, Only the Far Gap Decides: Offset Bridge-Clutter, Measured — Glued to the Near Flower Cannot Save a Broken Far Side, and the Half-Merge Band Hurts Far Less Than Expected

Author: Guangyi Zhao
Date: 2026-11-30
Subject: Offset bridge clutter between two flowers: full-merge threshold governed by the far-side gap, half-merge transition band and its harm asymmetry, measured on a controlled bench

## 1. Problem and background

In the 2026-11-16 study, a same-colour disc planted exactly midway between two flowers bridged them into one contour, and the full-merge rate was governed by the per-side gap g alone: 0.94–1.00 at g≤-1, 0.667 at g=0, 0.083 at g=3–5, 0 at g≥6. But a real bridge disc almost never sits at the midpoint. When it slides toward one flower, the two gaps become unequal. Does the full merge die by the larger far-side gap, or does the tight near side carry it? What does the half-merge transition band look like, and how much does it hurt? That study left this as a limitation; this one pays the debt.

I use only symmetric pairs (bloom–bloom BB, bud–bud bb) so that the only asymmetry is the disc offset. The disc moves along the pair axis toward flower B by δ = f × (d/2), f ∈ {0, 0.25, 0.50, 0.75}; gap G ∈ {8, 16, 24, 32}, disc radius rc ∈ {9, 12, 15} — 96 cells, 576 trials, design and six predictions frozen before the run (data/2026-11-30-offset-bridge-prereg.md). Both gaps are computable in advance: g_near = d/2 − δ − rc − r, g_far = d/2 + δ − rc − r. Bench, rendering and outcome definitions are identical to the 2026-11-16 study (six simulator foliage backgrounds, detector defaults min_area=120 / bloom_area_min=900 / kernel 7).

Replication anchor first: the 24 f=0 cells match the corresponding 2026-11-16 cells with a maximum difference of 0.0 — the seed scheme is isomorphic, so the offset columns grow out of the same bench as the original numbers.

## 2. Method

Six replicates per cell (six backgrounds, six orientations, midpoint jitter ±60 px). Three ledgers: merged_both (one ≥120 contour containing both flower centres), merged_one split by direction (the disc's contour contains one centre but not the other), and per-flower correct/migrated/lost plus end-to-end pair_tp/fp/fn under the series-standard greedy centre matching. Same-run references: single-bloom contour areas 3482.0/3888.5/3907.5, single-bud 459.0/453.0/447.0, in line with earlier runs.

The analysis bins all 96 cells two ways — by g_far and by g_near — against the symmetric curve recomputed pooled from the 2026-11-16 data (≤-1: 0.987, 0: 0.667, 1–2: 0.483, 3–5: 0.083, ≥6: 0).

## 3. Measurements

**Binning by the far gap tracks the symmetric curve; binning by the near gap produces no curve at all.** Merged_both by g_far: 0.991 at ≤-1 (symmetric 0.987), 0.667 at 0 (0.667), 0.258 at 3–5 (0.083 — the largest of the four bin differences, 0.175, still inside the pre-registered 0.20 tolerance), 0.003 at ≥6 (0). By g_near, the ≤-1 bin scores only 0.284: the disc can overlap the near flower outright and the full merge still fails seven times in ten, because the far side is still broken. Within the fixed g_near=-9.8 group, merged_both runs from 0.333 to 1.000 (range 0.667) as g_far varies — one near-side number, anything from one-third to certain merging.

The one out-of-line bin is g_far 1–2: 0.778 here versus 0.483 symmetric. It holds only four cells, two of them bb offset cells with g_near as deep as -17.5 and -9.8 (disc almost entirely on top of the near flower, its body reaching farther across). Too small to conclude; recorded as a lead for a denser retest, not a finding.

**The half-merge band is wide and clean.** Across the 63 cells with g_near≤3<g_far, the near-direction half-merge rate averages 0.963; across the 29 cells with g_far≤3 it averages 0.069 (those go straight to full merge). Far-direction half-merges never exceed 0.17 in any offset cell (f>0); the three cells above 0.17 are all f=0, where near/far labels are arbitrary. The transition state is therefore not a narrow seam: once the disc is offset, the intermediate state is almost always "disc glued to the near flower, far flower untouched."

**Offset shrinks the bridgeable gap faster than the pre-registered 2δ estimate, but the grid is too coarse for a coefficient.** At rc=15, the largest G still reaching merged_both≥0.50 falls from 32 at f=0 to 16 at f=0.25, 8 at f=0.50, and nothing at f=0.75; rc=9 and rc=12 show the same shape. With G on an 8 px grid and δ itself coupled to G (fixed f), only the direction is established.

**Full-merge harm matches the earlier study; half-merge harm is far lighter.** Full merges: bb 99/99 are TP0/FP1/FN2 (both buds lost, one phantom bloom reported); BB splits 44 TP0/FP1/FN2 and 18 TP1/FN1 out of 62. Half merges (379 events): the far flower is correct 1.000 of the time, and even the near flower is correct 0.934 — BB near side 206/206 correct, bud near side 148 correct and 25 migrated out of 173 (14.5%, the disc pushing its area over the 900 line). Monotonicity has no exceptions: in all 24 (pair type, G, rc) groups merged_both never rises with f, and intact rate grows by ≥0.30 from first to last f in 18 groups.

## 4. Analysis and trade-offs

One sentence: **the full-merge threshold is set by the far-side gap; the near-side gap has almost no say.** Mechanistically this is what a chain should do — a full merge needs one contour connected across both sides, and the morphological closing budget (about 3 px per side, from the 2026-11-16 study) cannot be spent twice. Gluing the disc hard onto the near flower only makes a bigger blob whose edge is exactly as far from the far flower as before. The deployment consequence is direct: when estimating bridge risk, measure the disc's gap to the *second-nearest* flower, not the nearest. Nearest-distance metrics systematically overstate full-merge risk and understate half-merge (reclassification) risk.

Second, offset splits the earlier study's compound harm apart. Full merges still cost FN2+FP1, but the abundant intermediate state costs only a 14.5% reclassification rate on near buds and nothing on near blooms. The further the disc slides, the more events degrade from "two flowers lost" to "one flower relabelled." Counting systems should grade the two states separately: full merge is a count-and-false-alarm ledger, half merge is mostly a classification ledger.

## 5. Limitations and open problems

- The g_far 1–2 bin has four cells and deviates by 0.295 from the symmetric line — the largest open point. A denser grid over that bin is needed to tell small-sample noise from a real "disc pressed onto the near flower bridges farther" mechanism.
- The 2δ coefficient was not measured: the 8 px G grid is too coarse and δ is coupled to G at fixed f. A follow-up should use an absolute δ grid ({0, 6, 12, 18} px) decoupled from G.
- Only axial offset was tested. A disc offset perpendicular to the axis widens both gaps at once and is a different geometry.
- Only symmetric pairs were tested. Mixed pairs (Bb) already carry a radius-driven asymmetry; whether offset can flip their binding side is untested and has been split into a follow-up topic.
- Prediction ledger: P1 half (three of four bins within 0.20, one small-sample bin out), P2 full, P3 full (the far-direction clause evaluated on f>0 cells, direction being meaningless at f=0), P4 half (direction yes, coefficient unmeasured), P5 missed — stated plainly: I bet the near flower's correct rate would trail the far flower's by ≥0.30; the measured gap is 0.066. Half-merging hurts the near flower far less than I bet, because joining a contour is not the same as losing the outcome: a bloom's area already sits above the 900 line and merging only adds, and only buds near the line get pushed over. P6 full.

## 6. References

- Raw data: data/2026-11-30-offset-bridge-bench.json; pre-registration: data/2026-11-30-offset-bridge-prereg.md; post-hoc summary: data/2026-11-30-offset-bridge-posthoc.json.
- Predecessors: 2026-11-16, "A Bridge Built, Two Flowers Lost" (symmetric bridging, per-side gap curve, compound harm); 2026-11-07, "Pressed Harder, Hurt Less" (single-host merge curve).
- Detector and simulator: the author's Bloom-Counter project (color-segmentation-v0.1, simulator.generate); parameters as stated in the text.

---

*All experiments, code and data in this article are the author's own clean-room work; no client information is involved.*
*Author: Guangyi Zhao.*
