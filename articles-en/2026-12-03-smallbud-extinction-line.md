# The Extinction Line Moved Only 3 Pixels — but the Bite Threshold Moved 7: Small-Bud Green-Occlusion, Measured

Author: Guangyi Zhao

## 1. Problem and background

The 2026-11-17 green-occlusion article measured exactly one bud radius: r=15, the top of the simulator's 11–16 interval. It closed with an explicit debt: an r=11 bud has a solo area of only about 250, barely twice the 120 area floor, so after a green disc bites off the same absolute area its extinction line — the range of centre distances over which the bud is lost 100% of the time — should be wider. Unmeasured.

The intuition looks easy to price. The r=15 bud's solo area is 454.0, a floor ratio of 3.78; r=11 sits near 250, a ratio of about 2.1. Nearly half the headroom gone, so the extinction line should push outward substantially. I even pre-registered numbers: dc* at least +3 at every disc size, at least +6 at the two larger discs (pre-registration data/2026-12-03-smallbud-extinction-prereg.md, frozen before the main run, predictions P1–P6).

The measurement split that intuition in half. In centre-distance terms the line did widen — by exactly 3 px at all three disc sizes, my registered lower bound, not the large-disc magnitude I bet on. Switch to bite depth and the picture inverts: the extinction bite threshold bite* is 14 for r=11 and 21 for r=15, a 7 px gap, and each value is constant across disc sizes (rc=12/24/36 alike). Extinction is decided neither by "how close the disc centre gets" nor by bite depth alone — the bite threshold itself moves with bud size. A side correction: the 2026-11-17 coarse grid never sampled dc 21–39 at rc=36, and this dense grid shows the r=15 line at that disc size is 30, not 21.

This run: 594 trials — two radii × three disc sizes × a step-3 dense dc grid × 6 repetitions.

## 2. Method

- Host: a single bud, radius r ∈ {11, 15}. r=15 is the in-run replication anchor (same bench, same protocol as 2026-11-17; its solo area and extinction line must line up); r=11 is the new size, the bottom of the simulator's 11–16 interval. Simulator foliage backgrounds (seeds 7001–7006), the simulator's own _draw_bud drawn in memory, no JPEG round-trip. Host centre jittered ±60 px around frame centre.
- Occluder: a solid disc in the simulator's leaf colour LEAF_BASE (BGR 45, 110, 55), drawn last, on top. Pre-run assertion as before: a pure block of that colour produces 0 petal-mask pixels (measured 0; the run only proceeds if the assertion passes). Radius rc ∈ {12, 24, 36}, identical to 2026-11-17.
- Positions: disc centre along 6 directions (rotated by repetition) at centre distance dc, swept from 0 in steps of 3 up to r+rc+9. The 2026-11-17 grid was coarse and uneven (formula-built candidate points, gaps up to 18 px); this run uses a dense grid precisely so the line's position is measured, not bracketed. Bite depth bite=r+rc−dc is recorded with every trial.
- Detection and three ledgers: detector defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN).
  - Fragment ledger (primary, as in 2026-11-17): contours intersecting the host disc with area ≥120 count as host fragments; each host is scored correct/migrated/lost by its largest fragment's label (no fragment = lost), with the largest fragment's area ratio and the fragment count recorded.
  - Mask ledger: post-morphology mask pixels inside the host disc, as a ratio to the solo reference (mask_ratio).
  - End-to-end ledger: the real detector, greedy centre matching against the single ground truth (label must agree, distance ≤max(38, 1.1r)), TP/FP/FN.
- Extinction-line definitions (frozen in the pre-registration): dc* = the largest dc with lost rate 1.00; transition band = the dc steps with lost rate strictly between 0 and 1; safe line dc_safe = the smallest dc with lost rate 0; bite* = r+rc−dc*.
- Solo references, measured in-run: r=11 solo contour area median 261.0 (floor ratio 2.175, mask pixels median 273); r=15 is 454.0 (floor ratio 3.783, mask pixels 477), digit-for-digit the 2026-11-17 value. A green disc alone on foliage: 3 sizes × 6 backgrounds = 18 runs, contours ≥120 always 0.

## 3. Measurements

### 3.1 The full table: dc* shifts by exactly +3, bite* by exactly −7

| rc | dc* (r=11) | dc* (r=15) | diff | bite* (r=11) | bite* (r=15) | safe line (r=11 / r=15) |
|---|---|---|---|---|---|---|
| 12 | 9 | 6 | +3 | 14 | 21 | 15 / 9 |
| 24 | 21 | 18 | +3 | 14 | 21 | 27 / 24 |
| 36 | 33 | 30 | +3 | 14 | 21 | 39 / 36 |

Read the dc* columns first. Both radii push outward in lockstep with disc size (dc* grows 12 per +12 of rc: dc*=rc−3 for r=11, dc*=rc−6 for r=15), and the radius difference is a constant 3 px shift that does not grow with disc size — my registered "≥6 at the large discs" never appeared. Now convert to bite*: r=11 reads 14 at all three disc sizes, r=15 reads 21 at all three. The bite threshold does not depend on disc size; it depends on host size, and the two differ by 7. In other words, killing a bud is not about the disc centre entering some distance: every dc* is smaller than its rc (9<12, 21<24, 33<36 and 6<12, 18<24, 30<36), so the whole extinction zone lies inside "the disc already covers the bud's centre". Read both ways it is the same fact — the disc must pass the centre by 3 px (r=11) or 6 px (r=15), rc−dc*; measured from the bud's far edge, the bite threshold is 14 versus 21. The threshold moves with host size; it is not a constant.

As a share of bud diameter, bite* is 14/22≈0.64 for r=11 and 21/30=0.70 for r=15. Two points cannot establish a constant share (see §5), but they already rule out two simple models: a size-independent threshold (the two numbers would be equal), and a threshold set purely by floor ratio (2.175 vs 3.783 is a ratio of 0.575; bite* ratio is 14/21=0.667 — with two points I fit nothing and just keep the ledger).

### 3.2 The transition band is one step wide: extinction is a cliff, not a slope

All six curves (2 radii × 3 disc sizes) have a transition band of exactly one dc step (step = 3 px): for r=11 the transition steps are dc=12 (lost 0.500), 24 (0.167) and 36 (0.833) at rc=12/24/36; for r=15 they are dc=21 (0.167) and 33 (0.167) at rc=24/36, and at rc=12 there is no transition step at all — dc=6 is fully extinct, dc=9 drops straight to zero lost (area ratio median 0.381 there, fragment area ≈173, just back above the floor). Safe line and dc* are never more than 6 px apart. The bud's death is the one 2026-11-17 described — the fragment falls under the floor, or the crescent is eroded through by the opening — with no intermediate state to stop in; what is new here is the cliff's measured position and width: ≤3 px, one step. Any inspection grading that bins centre distance in 10 px-plus bands will straddle this cliff and mix fully-extinct and fully-alive samples into one bin.

The survivors inside transition steps are worth a look. At r=11, rc=36, dc=36 the lost rate is 0.833, and even the surviving run's fragment is under 120 (area ratio median 0.0, mask_ratio 0.456): over 40% of the mask pixels remain, yet after the morphological opening no connected contour reaches 120. The final blow is delivered by the opening, not by area itself: at the dc* step of the six curves, mask_ratio is still 0.19/0.13/0.27 (r=11) and 0.20/0.23/0.18 (r=15) — the contour ledger is already at zero while a tenth to a quarter of the mask survives. Judging occlusion damage by mask-pixel share systematically understates the extinction zone.

### 3.3 Same-dc comparison: the small bud's area ratio falls first, extinction barely moves

Comparing area ratio cell by cell at fixed (rc, dc): in only 4 of 42 comparable cells does r=11 exceed r=15 by more than the tolerance (+0.03) — 9.5%, the worst at rc=36, dc=45 (+0.117, where both buds are already in the separated tail and area ratios sit in the 0.86–0.97 noise band). In the other 38 cells the small bud's area ratio is at or below the large bud's: under the same bite, the small bud loses relative area faster. That half matches intuition. The half that does not is §3.1: extinction moves only 3 px anyway. The reason is where the extinction decision sits — not on the front of the area curve but on its tail, and both tails are steep (r=15, rc=24: 0.498 at dc=24, 0.317 at 21, zero at 18; r=11, rc=24: 0.650 at dc=27, 0.478 at 24, zero at 21). A steep tail compresses a large area difference into a small dc difference. Extrapolating the extinction line from the front slope of the area-ratio curve overstates the small target's danger zone — which is exactly the mechanism behind my P3 magnitude miss.

### 3.4 Migration and FP: two ledgers at zero across 594 trials

Across both radii: migrated rate 0, end-to-end FP total 0, cells with ≥2 fragments 0 — the same bud morphology as 2026-11-17. A bud fragment's area only moves down; it never reaches the 900 migration line; with no splitting there is no split-type FP. Green occlusion's entire bill for buds is still one ledger: FN. Across 594 trials it under-reports quietly and leaves no spurious detection behind.

### 3.5 Prediction scorecard

- P1 (green invisible; replication anchor): half hit. Green alone 18/18 zero, r=15 solo area replicated digit-for-digit at 454.0, and rc=24's dc*=18 lands inside the registered 15±3 — all hit. But rc=36's dc* measures 30, outside 21±3. The miss is not this run's: the 2026-11-17 coarse grid had no sample between dc=21 and 39 and read "extinct at every dc≤21" as "the line is at 21". The dense grid fills the gap — every step from 21 to 30 is fully extinct, the line is at 30. The old article's directional claim (dc≤21 fully extinct) still stands; the line's exact position is corrected here.
- P2 (small-bud solo area): full hit. r=11 solo area median 261.0, inside [220, 290]; floor ratio 2.175, inside [1.83, 2.42].
- P3 (wider extinction line): half hit. Direction correct, and every disc size reaches the registered lower bound of +3; but "≥6 at rc=24/36" missed — the shift is a constant +3 that does not grow with disc size (§3.3 gives the mechanism: the decision point sits on the area curve's steep tail).
- P4 (lower area ratio at the same dc): full hit, on the registered criterion. 4 violations in 42 comparable cells (9.5%, under the 20% cap), the worst (+0.117) in the double-separated tail's noise band.
- P5 (migration and FP stay zero): full hit. Migrated 0, FP 0, no split cells.
- P6 (the lines converge in bite terms): missed, in the opposite direction. The bite* gap between radii is 7, larger than the dc* gap of 3 — switching to the bite frame widens the gap instead of closing it. The extinction line is not a pure geometric translation: the bite threshold itself moves with host size (14 vs 21). This is the run's most portable negative result, and it answers the topic's question — the extinction line does relate to the solo-area/floor ratio, but the relation lives in the threshold, not in the centre-distance shift; two radius points suffice to rule out a constant-threshold model, not to fix a functional form.

Three full hits, two half hits, one miss. Both misses (P3's magnitude, P6's direction) share one root: I extrapolated the extinction line linearly from area headroom without first measuring how steep the area curve's tail is, or the opening's final blow.

## 4. Analysis and trade-offs

Three judgements a deployment can take away.

First, look up small-target occlusion safe distances in a dense-grid dc* table; do not estimate them from area headroom. Dropping bud radius from 15 to 11 (solo area −43%) moved the extinction line by 3 px at every disc size and the safe line by 3–6 px. Estimating "area down 40%, so widen the danger band proportionally" would fence off nearly twice the necessary no-go zone; using the r=15 table for r=11 targets would miss the 3 px fully-extinct band outside it. The correct procedure is the one used here: measure dc* densely for each target size class, drive the table, extrapolate nothing.

Second, inspection distance bins must be finer than the transition band. The band is ≤3 px wide; 10 px-class bins put fully-extinct and fully-alive samples in the same bin, and the bin's measured "loss rate" then depends on which side the samples happen to land — not reproducible. On this bench a 3 px step was needed to see the cliff's shape at all; in a real system the bin width should be calibrated against a densely swept transition width first.

Third, do not use mask-pixel share as a proxy for occlusion damage. At the dc* steps mask_ratio still reads 0.13–0.27 while the contour ledger is fully extinct — the opening's erosion of thin crescents is a non-linear final blow, and a mask share that "still has a fifth left" already means zero detections. Monitor the quantity that actually decides extinction: whether the largest connected contour clears the floor.

No new deployment cost: all three are changes to acceptance-sample design and inspection grading, not to detector parameters or compute.

## 5. Limitations and open problems

- Only two radii were measured (11 and 15). The direction of bite*'s movement with radius is established (14 vs 21); its functional form (linear, proportional, floor-ratio-driven) is not. The midpoint r=13 and out-of-interval r=9/18 would pin the form down; left as a follow-up topic.
- The dc step is 3 px, so dc* and transition widths are resolved to 3 px; the uniform "+3" may hide 1–2 px differences between disc sizes. Resolving those needs step-1 densification around each dc*; not done in this run.
- The bite*-to-diameter shares (0.64 vs 0.70) carry sampling noise — a bud is a single ellipse so the noise is small, but each cell has only 6 repetitions; whether the share is constant is untested.
- The occluder is still one colour (foliage base) and one shape (solid disc), as in the earlier articles; only the bud host was measured — the extinction/splitting line for a small bloom (r=30) remains unmeasured (2026-11-17 measured blooms only at r=38).
- All evidence is still this simulator: the 14/21 bite* pair and the +3 dc* shift are numbers of this pipeline (kernel 7, this colour range, this drawing construction) and must be re-measured on another detector or on real photographs. What transfers is the structure: the extinction line moves outward as targets shrink but by far less than the area-headroom drop; the bite threshold moves with host size rather than staying constant; the transition band is narrow enough that bin width must be calibrated first; mask share understates extinction.

## 6. References

1. Earlier in this series: Guangyi Zhao, "The Leaf Covering It Reports Nothing" (2026-11-17) — the original single-host green-occlusion measurement and this article's topic source, including the r=15 coarse-grid extinction line (its rc=36 position is corrected here); "A Leaf Bridging Two Flowers: Zero Merges, 100% Double Kills" (2026-12-02) — the green-bridge bite summary (its "bite≥22 always extinct" is a post-hoc figure under a different bite definition — bridge bite per host versus this article's single-host bite — and the two number sets are not interchangeable).
2. Code under test: the Bloom-Counter repository's simulator/generate.py (_foliage_background, _draw_bud, LEAF_BASE) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This run's data (archived in the project data/ and mirrored into the tech-deep-dives repository's data/ with the Chinese article): 2026-12-03-smallbud-extinction-prereg.md (pre-registration, factor table, three-ledger definitions, P1–P6), 2026-12-03-smallbud-extinction-bench.py, 2026-12-03-smallbud-extinction-bench.json (99 cells, 594 trials, per-trial ledgers) with its progress.jsonl, and 2026-12-03-smallbud-extinction-posthoc.py / .json (extinction-line, transition-band and safe-line summaries, plus the P4 cell-by-cell comparison).

---

Author: Guangyi Zhao. The experiment design, code and data in this article are clean-room, self-owned work: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
