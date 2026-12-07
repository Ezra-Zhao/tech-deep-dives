# One Pixel, Twenty-Two Buds: How the Rounding Mode of a Shrinking Area Floor Actually Behaves — It Is All About Who Sits in the Boundary Band

Author: Guangyi Zhao
Date: 2026-12-06

## 1. Problem and background

A remark in the 2026-11-19 article in this series (§4, item 4) has been waiting for its own experiment: at small scales, contour areas are quantized and borderline cases arrive in batches, so "the rounding mode of the floor at small s (round vs. floor, a nominal difference of one pixel) is not an implementation detail — it is a real parameter that flips several targets." The supporting evidence at the time was a per-item audit: at s=0.22, bud contour areas clustered on 4.0, 5.5, 6.0, and whether the floor was 5 or 6 decided the fate of five buds of area 5.5. But the rounding mode itself was never swept on its own; it sat inside the line `round(120·s²)`, moving together with the margin grid.

This round isolates it. Same bench, same images, same kernel and class threshold — only the rounding of the min_area floor `120·s²` changes: round (current), floor, ceil. Across six scales at s ≤ 0.3, I count how many buds each mode flips and how much clutter it leaks. The question is narrow: what is one pixel of rounding worth, in targets?

The structural facts first. The nominal floor `120·s²` at the six scales is 10.8, 5.808, 3.888, 2.7, 1.728, 1.2:

| s | nominal 120·s² | round | floor | ceil |
|---|---|---|---|---|
| 0.30 | 10.8 | 11 | 10 | 11 |
| 0.22 | 5.808 | 6 | 5 | 6 |
| 0.18 | 3.888 | 4 | 3 | 4 |
| 0.15 | 2.7 | 3 | 2 | 3 |
| 0.12 | 1.728 | 2 | 1 | 2 |
| 0.10 | 1.2 | 1 | 1 | 2 |

Each scale has at most two distinct floors, exactly 1 px apart, so the three-arm comparison collapses to two arms per scale — and the pairing flips at s=0.10, where floor joins round and ceil is the odd one out. The real question can therefore be restated: how many contours have raw area inside the boundary band [lower floor, upper floor), and who are they? An empty band means no rounding choice can flip anything. A crowded band means one pixel is a life-or-death line for a whole batch.

## 2. Method

The bench is verbatim the one from 2026-11-19 and 2026-12-04: the original four scenes (seeds 101/202/303/404; 210 targets — 76 buds, 134 blooms), the same 256 planted clutter items (pooled: 112 truly sub-floor by nominal area, 128 sub-floor by radius label), the P route — whole-image INTER_AREA downscale, odd(7s) morphological kernel, class threshold `round(900·s²)` held identical across arms so that only the min_area floor moves. Scales: {0.30, 0.22, 0.18, 0.15, 0.12, 0.10}. Each arm at each scale runs detection on both clean and planted images, scored pooled with the same per-centre, label-matched protocol as the earlier articles.

A flip census accompanies the detection runs: at each scale, take every post-morphology contour in the small frames and count how many fall inside the boundary band [lo, hi) — split into planted-image contours, clean-image contours, and clean-image contours containing a bud centre. The census definition was corrected once mid-flight: the first version counted only contours with area exactly equal to lo, which misses half-integer areas such as 5.5 (at s=0.22 it reported an empty band while the detection ledger showed +5 buds). Recounting over the interval [lo, hi) reconciled the two ledgers; the first-pass data is kept on file and the correction is disclosed in §5.

Predictions were frozen before the run (data/2026-12-06-floor-rounding-prereg.md), six of them, including two read straight off old ledgers: the round arm would replicate the 2026-12-04 m=0 baseline digit for digit, and the floor arm at s=0.22 would recover exactly 5 buds (0.9079 → 0.9737) at zero extra leakage. I also predicted bud gains of at most 2 at s=0.15 and s=0.12 (morphology was supposed to dominate there), at least one in-band contour at every scale, and no F1 movement beyond 0.05 anywhere.

## 3. Measurements

### 3.1 Replication first

The round arm reproduces the 2026-12-04 m=0 cells exactly at all five overlapping scales — bud recall 0.9079 / 0.7632 / 0.2763 / 0.1184 / 0.0132, total recall and true-sub-floor leakage (0 / 0 / 1 / 6 / 2) all matching digit for digit. The bench did not drift; every difference below belongs to the rounding mode.

### 3.2 The six scales

Pooled headline numbers (clean-image bud recall / planted-image precision / planted-image F1 / true-sub-floor leaks / total detections):

| s | arm (floor) | bud recall | precision | F1 | true-sub leaks | detections |
|---|---|---|---|---|---|---|
| 0.30 | round/ceil (11) | 1.0000 | 0.7581 | 0.8624 | 0 | 277 |
| 0.30 | floor (10) | 1.0000 | 0.7343 | 0.8468 | 0 | 286 |
| 0.22 | round/ceil (6) | 0.9079 | 0.7556 | 0.8445 | 0 | 266 |
| 0.22 | floor (5) | 0.9737 | 0.7574 | 0.8548 | 0 | 272 |
| 0.18 | all three (4/3/4) | 0.7632 | 0.7540 | 0.8225 | 0 | 252 |
| 0.15 | round/ceil (3) | 0.2763 | 0.7766 | 0.7518 | 1 | 197 |
| 0.15 | floor (2) | 0.5658 | 0.7231 | 0.7743 | 5 | 242 |
| 0.12 | all three (2/1/2) | 0.1184 | 0.7312 | 0.6869 | 6 | 186 |
| 0.10 | all three (1/1/2) | 0.0132 | 0.8065 | 0.6849 | 2 | 155 |

Round and ceil are identical at 0.30–0.12 (same floor, same result), floor and round identical at 0.10. Only three scales have any news at all, and each tells a different story.

### 3.3 s=0.22: the free lunch, replicated per item

The floor arm moves bud recall 0.9079 → 0.9737, exactly +5 buds, matching the 2026-11-19 audit item for item (floor 6 → 5 rescues the five buds of area 5.5). Leakage stays at zero under both the true-sub-floor and radius-label definitions, and precision even ticks up (0.7556 → 0.7574; of the 6 extra detections, 5 are real buds). The census agrees per item: the clean-image band [5, 6) holds exactly 5 contours, all containing bud centres; the planted-image band holds 6 (5 buds + 1 other), matching the +6 detection difference. At this scale, rounding down *is* the free lunch the earlier article found at margin −0.15 — because they are the same one-pixel step.

### 3.4 s=0.15: twenty-two buds were sitting in the band

The surprise of the round is at s=0.15. The floor arm (floor 3 → 2) moves bud recall 0.2763 → 0.5658 — **+22 buds** — and total recall 0.7286 → 0.8333. My preregistered cap of ≤2 was wrong by more than an order of magnitude, and the fault is in how I read my own earlier ledger, not in the data. The 2026-12-04 loss decomposition booked 17 of the 55 buds lost at s=0.15 as "floor losses" and 38 as morphological — those 17 are precisely the buds whose contours survive with area below the floor line, and lowering the floor to 2 was always going to recover the ones with area ≥ 2. In the preregistration I misread "morphology holds the majority" as "the floor ledger is small" and capped the gain at ≤2, contradicting my own published numbers. The census books the population explicitly: the clean-image band [2, 3) holds 22 contours, exactly 17 of them containing a bud centre — the same 17 as the 2026-12-04 floor losses, item for item. The detection gain is 22 — the totals agree exactly (22 against 22); per-item attribution covers the 17 centre-containing contours, and the remaining 5 are most plausibly bud fragments that do not contain the centre and get claimed through the scoring tolerance. That attribution was not isolated per item and is reported as such. On the planted side the band holds 45 contours and the detection total rises by exactly 45.

The cost side, same scale: true-sub-floor leaks rise 1 → 5, precision falls 0.7766 → 0.7231 (−5.35 points), yet F1 improves (0.7518 → 0.7743) because the recall gain outweighs the precision loss. So at 0.15, floor is not a free lunch; it is a genuine trade — 22 buds against 4 extra leaks and 5.35 points of precision, favourable under F1, debatable under a counting-purity criterion.

### 3.5 s=0.18, 0.12, 0.10: the band is empty

At the remaining three scales all three arms are identical in every metric, down to the last detection. The census says why in one line: the boundary band contains zero contours at all three — [3, 4) at 0.18, [1, 2) at 0.12, [1, 2) at 0.10. Quantization here does not mean "areas cluster on half-integers"; it means the area distribution jumps clean over the band. At 0.12 and 0.10, surviving contours have area 0 (a single-pixel contour has contourArea 0) or ≥ 2; [1, 2) is a gap. The most dramatic case is 0.10: ceil doubles the floor from 1 to 2 and nothing moves — bud recall, leaks (still 2; both leaking items have area ≥ 2), detection total (155). My preregistered P5 ("at least one in-band contour at every scale") misses at three scales, and I record it plainly: quantization guarantees discrete area values, not occupancy of every integer band.

One reverse entry at s=0.30: the floor arm gains no buds (recall was already perfect) but admits 9 extra band contours (the planted-image census finds exactly 9 in [10, 11), none containing a bud centre, matching the +9 detections), radius-label leaks go 0 → 1, precision drops 2.38 points, F1 drops 0.0156. When the band holds only clutter, rounding down is pure cost.

## 4. Analysis and trade-offs

The six scales assemble into one decision rule: **the entire effect of the rounding mode equals boundary-band population × band composition.** Empty band (0.18 / 0.12 / 0.10): the three modes are equivalent, pick any. Buds only (0.22): floor is a free lunch. Mixed (0.15): floor is a real trade, F1-positive and purity-negative. Clutter only (0.30): floor is pure cost. The rounding mode has no systematic advantage of its own — round never actually loses anywhere in this sweep; the five buds it "loses" at 0.22 are floor's gain only because that band happened to hold nothing but buds.

In the margin-grid language this series uses, one pixel at scale s is worth 1/(120·s²) of nominal margin: ≈0.09 at 0.30, ≈0.17 at 0.22, ≈0.37 at 0.15, ≈0.83 at 0.10. At 0.15 the round-vs-floor argument is a 0.37-margin argument — larger than the whole feasible band debated in the 2026-12-04 article. At 0.10 one pixel is 0.83 of margin in a band that had already closed entirely; the measurement confirms it flips nothing. Three deployment rules follow:

1. Keep round as the default. No scale in this sweep shows a systematic disadvantage for round, and the risk of touching the rounding code exceeds the demonstrated benefit.
2. Before tuning any floor at small s, run the boundary-band census — count the contours inside [lo, hi) and their composition. Empty band: do not bother, nothing can move. Crowded, bud-heavy band: floor earns a place in the parameter table as a formal deployment parameter, booked as a trade (expected recall gain against expected leaks), never reported on the benefit side only.
3. Never quote a small-s margin prescription at finer granularity than one integer pixel. From s=0.15 down, a ±0.15 margin discussion is smaller than the rounding noise; writing m to two decimal places there is false precision.

## 5. Limitations and open questions

- One attribution remains un-isolated: of the 22 buds gained at s=0.15, only 17 are matched by centre-containing band contours; the other 5 are explained — not verified per item — as centre-less fragments claimed through the scoring tolerance. This does not contradict the 2026-11-19 finding of zero tolerance share (that was s=0.22 at floor 6), but the difference in tolerance share between scales deserves its own measurement.
- The first-pass census error is disclosed in §2: counting only contours with area exactly equal to lo misses half-integer areas and produced a false "empty band" at 0.22; only the clash with the detection ledger caught it. The quantum of contour area here is 0.5, not 1 — any census that bins areas by integer points must clear that hurdle first.
- Band population is seed-dependent. The compositions found here (all buds at 0.22, all clutter at 0.30) will change with another seed set; the per-scale conclusions should be cited by band composition, not by s value.
- Only the min_area rounding was varied. The class threshold `900·s²` (nominal 20.25 at s=0.15, exactly 9.0 at s=0.10) and the kernel rounding odd(7s) (whose shift/extinction ledgers were isolated on 2026-12-05) were held fixed. Class-threshold rounding flips category migrations rather than survival — a differently shaped ledger, left as a follow-up topic.
- All results are specific to this simulated bench and this detector (HSV segmentation + morphology + contourArea). The boundary-band method transfers to real images; the per-scale numbers do not.

## 6. References

- Raw data for this round: data/2026-12-06-floor-rounding-bench.json (six scales × three arms, full ledgers); posthoc accounting: data/2026-12-06-floor-rounding-posthoc.json (replication check against the 2026-12-04 baseline and the corrected band census); census rerun: data/2026-12-06-floor-rounding-census2.py and -census2.json; preregistration: data/2026-12-06-floor-rounding-prereg.md (P1 hit, P2 hit, P3 missed at s=0.15 — predicted ≤2, measured +22; P4 missed at s=0.12 — predicted ≥8 leaks, measured 6, same as round; P5 missed at three scales; P6 hit).
- Earlier articles in this series: 2026-11-19, "A 40% Higher Floor Costs 30% of the Buds When You Move Away" (§4 item 4 is the origin of this topic; the s=0.22 per-item area audit); 2026-12-04, "The Band Does Not Narrow Gradually — It Widens, Then Vanishes" (the m=0 baseline and loss decomposition); 2026-12-05, "The Tail Was Not Blown Out by the Kernel" (the kernel rounding ledgers); 2026-11-08, "A 40% Higher Floor Costs Not a Single Bud" (the margin prescription and m-grid conventions). All in the same repository under articles/ and articles-en/.
- Detector and simulator: the Bloom-Counter repository, simulator/generate.py and detector/color_segmentation.py (_petal_mask; detect applies area ≥ min_area, so an exactly-on-the-floor contour passes); OpenCV documentation for contourArea and morphology (docs.opencv.org).

---

Author: Guangyi Zhao

Clean-room statement: the experimental design, bench code, and all data in this article are the author's own clean-room work, run on a self-built simulated bench; no client data, client systems, or third-party proprietary code are involved.
