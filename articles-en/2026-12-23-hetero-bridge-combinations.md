# One Side Inside the Line, One Side Outside: Hetero-Angle, Hetero-Side Bridge Combinations, Measured — Full Merging Follows Each Side's Own Account, and Single-Side Bridging Hangs Only on the Inside Side

Author: Guangyi Zhao
Date: 2026-12-23

## 1. Problem and Background

The bridging criterion in this series has always had one untested soft spot: it was measured on symmetric designs. The 2026-12-15 article pinned both buds to the same rotationsetting, and after the preregistered retest of 2026-12-22 the criterion became a two-parameter statement — full merging holds exactly when (on this bench, over the sampled grid) both sides' actual gaps g_act stay within their own rotationsetting thresholds, T(min)=6 and T(mid)=4. The problem is that in a symmetric pair the two sides always advance and retreat together: same g_act, same threshold, either both inside or both outside. So the AND wording — "both sides must be inside" — was only ever supported on the diagonal slice. What happens in a hetero-side combination, one side inside and the other outside — does full merging drop to zero, or does the inside side "carry it across"? That was never measured. In real scenes the two buds' rotations are drawn independently, and identicalsetting-and-gap pairings are only a small subclass; hetero-side combinations arise structurally, and the symmetric pair is the laboratory simplification made to isolate variables.

This round is a preregistered test of hetero-angle combinations (data/2026-12-23-hetero-bridge-prereg.md, frozen before the run, with P1–P7): one bud at min (0°), the other at mid (45°), both angle orders, radii 13 and 15, nominal per-side gap g from 0 to 5, 24 repetitions per cell, 576 trials in total. The nominal gaps are equal on both sides, but the half-extents differ (the min side has the larger offset, the mid side the smaller), so the actual gaps naturally fall one inside, one outside; with the two thresholds also differing (6 vs 4), each radius gets its own hetero-side window segment.

The conclusion up front: **the AND criterion produced no exception cell in hetero-side combinations — in all 24 cells, the full-merge rate, left-bridge rate and right-bridge rate matched the predictions derived before the run from T(min)=6 and T(mid)=4 (24/24); in the hetero-side windows full merging never occurred, and the inside side bridged alone without carrying full merging with it.** A note on evidence strength first: these predictions were mechanically derived from thresholds already retested in the previous round, so a perfect match has limited confirmatory force (§3.5). What this round actually establishes is that the previously unsampled hetero-side region does not conflict with the per-side thresholds, and that the single-side bridging state was measured for the first time — not that the thresholds were independently proven again.

## 2. Method / Architecture

The bench is verbatim the 2026-12-22 one: six foliage backgrounds (seeds 7001–7006, 1280×960); the bud-pair axis fixed horizontal, both buds drawn at fixed rotations (same colour, same semi-axes (0.55r, r), same outline stroke as the simulator's _draw_bud, with the left and right rotations set independently); the bridge disc a solid pink circle (147,20,255) of radius rc=9, drawn last at the midpoint of the line joining the two centres; detector defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN).

Factors: radius r ∈ {13, 15}; rotation combination (left, right) ∈ {(min, mid), (mid, min)}; per-side nominal gap g ∈ {0,1,2,3,4,5} (equal on both sides, G = 2(9+g)), 24 repetitions per cell, 2×2×6×24 = 576 trials. The midpoint-jitter seed formula is the same construction as 2026-12-22 (71000 + rep×131 + G×7 + rotL + rotR + r×1000; for equal rotations it differs from the original formula by one rot constant, so overlapping quantities with the 2026-12-22 article are compared by step position only, not bitwise).

Three outcomes, recorded per trial: full merging (one ≥120 contour contains both bud centres); left bridging (one ≥120 contour contains the left centre and the bridge-disc centre, i.e. the midpoint); right bridging (likewise). Half-extent references as before: each (r, rot) combination drawn alone, centred, six times, taking the median maximum-x half-extent e of the containing contour, with per-side g_act = g + (r − e).

The per-side pass conditions derived before the run from the 2026-12-22 thresholds (written into the preregistration): for r=13, the min side has g_act = g+5 and passes iff g≤1, the mid side has g_act = g+2 and passes iff g≤2; for r=15, the min side has g_act = g+6 and passes iff g≤0, the mid side g_act = g+2 and passes iff g≤2. The AND prediction follows: r=13 fully merges only at g≤1, g=2 is a single-side window where mid bridges alone, and at g≥3 both sides are outside; r=15 fully merges only at g=0, g∈{1,2} is the single-side window, and at g≥3 both sides are outside.

## 3. Measurements

### 3.1 Half-extent references replicate (P1 fully hit)

All six reference readings within each combination are identical; the medians are 8 (min) / 11 (mid) for r=13 and 9 / 13 for r=15, matching the 2026-12-22 values exactly (4/4 replication). The per-side g_act values and pass conditions of §2 stand unchanged.

### 3.2 The full table: 24 cells against prediction (P2, P3, P4 fully hit)

Each row below is one (r, g) pair, giving "full merge / min-side bridge / mid-side bridge" (grouped by rotation, not by left/right position; the two angle orders are merged — their results agree cell by cell, see §3.4; wherever the text says "cells" it means the 24 cells with angle orders expanded, while the table's 12 rows are the angle-order-merged count):

| Radius | g | Full merge | Min-side bridge | Mid-side bridge | Form |
|---|---|---|---|---|---|
| 13 | 0 | 1.000 | 1.000 | 1.000 | both inside |
| 13 | 1 | 1.000 | 1.000 | 1.000 | both inside (min side on the line, g_act=6) |
| 13 | 2 | 0.000 | 0.000 | 1.000 | single-side window (mid bridges alone) |
| 13 | 3 | 0.000 | 0.000 | 0.000 | both outside |
| 13 | 4 | 0.000 | 0.000 | 0.000 | both outside |
| 13 | 5 | 0.000 | 0.000 | 0.000 | both outside |
| 15 | 0 | 1.000 | 1.000 | 1.000 | both inside (min side on the line, g_act=6) |
| 15 | 1 | 0.000 | 0.000 | 1.000 | single-side window |
| 15 | 2 | 0.000 | 0.000 | 1.000 | single-side window (mid side on the line, g_act=4) |
| 15 | 3 | 0.000 | 0.000 | 0.000 | both outside |
| 15 | 4 | 0.000 | 0.000 | 0.000 | both outside |
| 15 | 5 | 0.000 | 0.000 | 0.000 | both outside |

Full-merge steps: between g=1 and 2 for r=13, between g=0 and 1 for r=15, exactly the AND prediction cell by cell (P2 fully hit). In the three single-side window cells (r13 g=2, r15 g=1, r15 g=2), full merging is 0.000, the mid side bridges at 1.000 and the min side at 0.000 — the inside side really does hang onto the bridge disc alone, but does not carry the other side into a full merge (P3 fully hit). All three rates are zero in the twelve g≥3 cells (P4 fully hit). The posthoc script compared every cell against prediction: full merge, left bridge and right bridge each match in 24/24 cells.

### 3.3 Grouping by side: each side keeps its own account

Grouping the 48 side samples (24 cells × 2 sides) by (rotationsetting, that side's g_act): the min side bridges at 1.000 for g_act=5, 6 and 0.000 for 7–11; the mid side bridges at 1.000 for g_act=2, 3, 4 and 0.000 for 5–7. Each side's bridging is decided only by its own g_act and its own threshold, regardless of the other side's rotation or pass/fail — across all combinations in this round, the other side's state changed no side's rate in any cell. Per-trial equivalence check: "full merge ⟺ left bridge ∧ right bridge" holds with zero exceptions in 576 trials (P6 fully hit). That equivalence itself is close to a geometric identity (if both buds connect to the same bridge-disc contour, they belong to one contour), and I do not use it as evidence of independence; the independence evidence is the per-side grouping — each side's pass depends only on its own (g_act, T), with the other side's condition never altering any side's rate.

### 3.4 Angle-order invariance and no partial rates (P5, P7 fully hit)

For the same (r, g), the (min, mid) and (mid, min) orders have identical full-merge rates, and their single-side bridge rates correspond after swapping sides (P7 fully hit): within this round's two orders, the criterion is symmetric in left/right position — the same rotation side gives the same result whether it sits on the left or the right. All three rates in all 24 cells take only 0.000 or 1.000, with all 24 repetitions in a cell agreeing; no cell lands in between (P5 fully hit; as in earlier rounds this describes the sampled integer-g grid, sub-grid transitions were not sampled).

### 3.5 Preregistration scorecard

P1 (half-extent replication) fully hit: 8/11 and 9/13 identical. P2 (AND full-merge steps) fully hit: the step sits at 1/2 for r=13 and 0/1 for r=15, same position in both orders. P3 (single-side windows) fully hit: in all three window cells mid bridges alone at 1.000, min side 0.000, full merge 0.000. P4 (both-outside zero) fully hit: all three rates zero in the twelve g≥3 cells. P5 (no partial rates) fully hit. P6 (per-trial equivalence) fully hit: zero exceptions in 576 trials. P7 (angle-order invariance) fully hit: all 12 order pairs agree cell by cell. None of the seven predictions missed — which is not surprising: every prediction was mechanically derived from the previous round's retested thresholds. The value of this round is not "calling it right"; it is that the never-sampled hetero-side region produced no exception cell, exactly where a wrong AND criterion would have been most likely to break.

## 4. Analysis and Trade-offs

First, the evidence for the two-side criterion is now filled in for the min/mid hetero-angle region. Symmetric designs could only establish the step when both sides advance and retreat together; this round shows that in hetero-side combinations the per-side judgements do not influence each other: each side passes by its own account, and full merging takes the AND of the two sides. The caveat that had to accompany citations of the 2026-12-15 and 2026-12-22 two-side statements — "hetero-side combinations untested" — can be dropped within this bench, at rc=9, for the min/midsetting pair; uncovered dimensions such as max-setting hetero combinations, hetero-radius pairs and offset bridge discs remain on the limitations list in §5 and are not discharged by this round.

Second, single-side bridging is an independently bookable intermediate state that earlier benches never measured. Under the full-merge outcome, a single-side window cell scores 0 (the two buds did not become one), yet in the image the mid-side bud is already joined to the bridge disc in a single contour: contour counting undercounts by one, and that contour's area and classification are polluted. Such "half merges" arise structurally under random rotations (with the two sides drawn independently, one-in-one-out is one of the generic combination types; its exact share depends on the rotation distribution, which this round did not measure, and I put no number on it). A candidate explanation, still to be verified, is that the transition-band slope seen in earlier rounds when binning by nominal g may partly consist of this layer on top of the spread of g_act: a fraction of samples in a bin are single-side bridges rather than full merges or clean separations. Confirming that requires going back to the random-rotation arm and measuring single-side bridge rates per trial; here it is recorded only as a candidate. Whatever the share, if counting errors are ever graded, single-side bridging deserves its ownsetting rather than being folded into "not merged".

Third, the prescription is unchanged and the bookkeeping division is clearer: grade risk by per-side actual gap (each side's g_act against that side's own T(rot)), take the AND of the two sides for full-merge risk, and judge single-side bridging risk per side. The two radii put their single-side windows in different places (r=13 only at g=2; r=15 at g=1–2), and the root cause is still that the min side's offset grows with r (5→6) while the mid side's offset does not (2) — radius enters the ledger only through the min side's offset, consistent with the 2026-12-22 conclusion that g_act accounting absorbs radius.

## 5. Limitations and Open Questions

- Only the min/mid hetero-angle pair was tested: the maxsetting (90°) and the remaining combinations (min/max, mid/max) were not; T(max) was likewise not measured in the 2026-12-22 round (the maxsetting was skipped there as having no discriminating power), so the hetero-angle table still lacks the max row.
- Both buds share one radius: hetero-radius pairs (mixed large/small r, with different envelopes per side) were not measured and are already queued as a topic (item 54 in the same line); the per-side independence shown here was established at equal radii.
- The downstream cost of single-side bridging was judged only qualitatively (one undercount, area pollution); its actual error magnitude for counting and classification was not measured in this round — that needs a return to full-scene counting outcomes.
- The pair axis is fixed horizontal and the bridge disc centred: bridge-disc offset (asymmetric nominal gaps, measured under symmetric rotations on 2026-11-30) combined with hetero angles was not tested.
- All evidence is still from this simulator: the T values, offsets and window positions are numbers of this pipeline (kernel 7, this colour range, this drawing function, rc=9). What transfers is the method — a joint criterion obtained from a symmetric design earns its full evidence only after a cell-by-cell retest under hetero-side combinations.

## 6. References

1. Previous work: Guangyi Zhao, "The Step Is Real, but There Are Two of Them" (2026-12-22) — the two-parameter criterion T(min)=6, T(mid)=4 and the half-extent accounting from which every prediction in this article was derived; "The Transition Band Is Not Noise" (2026-12-15) — the g_act accounting and the original two-side statement; the offset-bridge clutter measurement (2026-11-30) — the symmetric-rotation version of bridge-disc offset.
2. Code under test: the Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector, defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under data/ in this project and synced with the Chinese version to the tech-deep-dives repository's data/): 2026-12-23-hetero-bridge-prereg.md (preregistration, factor table and P1–P7), 2026-12-23-hetero-bridge-bench.py, 2026-12-23-hetero-bridge-bench.json (per-trial three outcomes for 576 trials, plus half-extent references), 2026-12-23-hetero-bridge-posthoc.py and 2026-12-23-hetero-bridge-posthoc.json (per-cell prediction scorecard, per-side grouping and equivalence check, recomputed from the raw values).

---

Author: Guangyi Zhao. The experimental design, code and data in this article are clean-room work of my own: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
