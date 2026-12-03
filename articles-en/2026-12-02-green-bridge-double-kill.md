# A Leaf Across Two Flowers: Zero Merges, Total Double Kills — A Heterochromatic Bridge, Measured

Author: Guangyi Zhao
Date: 2026-12-02

## 1. Problem and background

The "bridge" has appeared twice in this series, both times in the same colour as the flowers. A pink disc laid across the midpoint of two flowers adds shared area inside the petal mask and welds the pair into one contour: on 2026-11-16 every full merge crossed the 900-px classification threshold, so each event cost both buds and added one phantom bloom; on 2026-12-01, smaller buds whose merged area stayed under 900 degraded gracefully to a single lost count. Both times, the damage rested on one premise: the bridge *exists* in the mask.

On 2026-11-17 I changed the colour. A leaf-green disc over a single flower adds nothing to the mask; it only subtracts — a bud covered near its centre vanishes outright, a bloom gets bitten into petal islands. That article left one question open: what if the green disc is not centred on one flower but laid across the seam between two neighbouring flowers, biting both at once? Same-colour intuition suggests some heterochromatic analogue of merging. Heterochromatic mechanics suggest the opposite: the disc connects nothing, it only digs from both sides. This article measures it (pre-registration `data/2026-12-02-green-bridge-prereg.md`, frozen before the main run, predictions P1–P6).

The bench is the series' own: foliage backgrounds (seeds 7001–7006), the simulator's own drawing functions, the detector's defaults (min_area=120, bloom_area_min=900, kernel 7). Pairs are same-type and symmetric — bud–bud at r=15, bloom–bloom at r=38. The green disc sits at the pair midpoint with radius rc ∈ {18, 30, 42}; the edge-to-edge gap G runs over 0–48 in seven steps; six repetitions per cell, 252 trials in total. Each flower's distance to the disc centre, dc_pair=(2r+G)/2, is exactly the dc of the 2026-11-17 single-host experiment, so the two studies can be read against each other.

The headline results. **The merge rate is literally zero**: in 252 trials, no single contour was ever claimed as a fragment by both flowers — not even at G=0, where the pair nominally touches. The disc is drawn last, exactly on the seam, and bites away the facing side of each flower first; there is no junction left to merge through. **Double kills (both hosts scored lost in the same trial) arrive in blocks on bud pairs**: an rc=30 disc kills both buds in every trial at G≤16, and rc=42 keeps killing up to G=40. The boundary is drawn not by the gap G but by each flower's bite depth, bite = r + rc − dc_pair: every cell with bite ≥ 22 is a total kill, the two cells at bite = 18 are transitional (single kills outnumber double kills), and below that only area shrinks. Bloom pairs, in the same cells, do not move at all: 126 trials, zero lost, zero migrated — even the deepest cell (G=0, rc=42, where the disc reaches past each bloom's centre) only halves the measured area (median ratio 0.496) while both blooms are still detected, correctly labelled. False positives across all 252 trials: zero. A heterochromatic bridge manufactures no phantom detections; it only makes real flowers quietly disappear.

## 2. Method

- Pairs: same-type, symmetric only. Buds r=15 (top of the simulator's 11–16 range, same convention as 2026-11-16/11-17/12-01), blooms r=38 (representative of 30–49). Drawn with the simulator's own `_draw_bud` / `_draw_bloom` on its own foliage backgrounds, never saved through JPEG. Pair orientation rotates across repetitions (horizontal, vertical, both diagonals); the midpoint jitters ±60 px around the frame centre.
- Heterochromatic bridge: a solid disc in the simulator's leaf colour LEAF_BASE (BGR 45, 110, 55), centred on the pair midpoint, drawn last, on top. Pre-run assertion, as on 2026-11-17: a pure block of this colour must produce zero pixels in the detector's `_petal_mask` (measured 0; the run only proceeds if the assertion passes). Radius rc ∈ {18, 30, 42}.
- Gap G: edge-to-edge distance at nominal radius (centre distance d = 2r + G), seven steps 0, 8, 16, 24, 32, 40, 48. Six repetitions per cell; full factorial 2 pair types × 7 gaps × 3 radii = 252 trials.
- Four ledgers, detector defaults throughout (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN):
  - *Fragment ledger* (primary, as on 2026-11-17): any contour of area ≥120 intersecting a host's disc is a fragment of that host; each host is scored correct/migrated/lost by its largest fragment's label against the truth (no fragment = lost), with the largest fragment's area recorded as a ratio to the same-run solo reference median.
  - *Merge ledger*: a contour appearing in both hosts' fragment sets counts as shared_contour.
  - *Pair-outcome ledger*: the two hosts' outcomes combine into both_correct / one_lost / both_lost / any_migrated (lost takes precedence when both appear).
  - *End-to-end ledger*: the real detector, greedy centre matching against the two truths (label must match, distance ≤ max(38, 1.1r)), TP/FP/FN.
- Solo references, same run: median contour area 454.0 for a lone bud (digit-for-digit the 2026-11-16/11-17 value — the replication anchor holds) and 3864.0 for a lone bloom (the 2026-11-17 value). A green disc alone on foliage: zero contours ≥120 in all 18 combinations of radius and background.

## 3. Measurements

### 3.1 The merge ledger: 252 trials, zero shared contours

shared_contour is 0.000 in all 42 cells, including the three bud-pair cells at G=0. Two layers to this. The first is definitional: the green disc is absent from the mask, so it cannot serve as shared area between the flowers the way a pink disc does — the bridge has no span. The second layer is not definitional: at G=0 the two buds nominally touch edge to edge, and with no disc at all they do sometimes weld into one contour on their own (the 2026-12-01 no-bridge control measured a 0.333 direct-merge rate for r=15 buds at G=0). That path is blocked too — the disc, drawn last and sitting exactly on the seam, bites a chunk out of each flower's facing side, and the two remainders are left separated by the disc itself. A heterochromatic bridge does not merely fail to merge; it actively un-merges pairs that would have merged by themselves.

Fragment counts tell the same story from the other side: across all 504 hosts, the fragment count is only ever 0 or 1 (blooms always 1; buds 138 ones and 114 zeros). No host is ever cut into two or more pieces. That differs from the single-host concentric case of 2026-11-17, where a centred disc split a bloom into 3–6 petal islands. A bridge-position disc bites from one side, not over the centre; what remains is one connected, smaller flower. Splitting is the signature of a disc over the centre; the bridge position only ever produces a notch.

### 3.2 Bud pairs: the double-kill boundary is drawn by bite depth, not by gap

The both_lost rates for bud pairs (rows G, columns rc):

| G | dc_pair | rc=18 | rc=30 | rc=42 |
|---|---|---|---|---|
| 0 | 15 | 0.000 | 1.000 | 1.000 |
| 8 | 19 | 0.000 | 1.000 | 1.000 |
| 16 | 23 | 0.000 | 1.000 | 1.000 |
| 24 | 27 | 0.000 | 0.000 (one_lost 0.667) | 1.000 |
| 32 | 31 | 0.000 | 0.000 | 1.000 |
| 40 | 35 | 0.000 | 0.000 | 1.000 |
| 48 | 39 | 0.000 | 0.000 | 0.000 (one_lost 0.333) |

rc=18 kills nothing: even at G=0 the bud's area ratio is 0.354, a remainder of about 160 px, above the 120 floor. rc=30 is a total kill through G=16, transitional at G=24 (four single kills, two clean trials in six), and mere area loss from G=32 on (ratios 0.557–0.901, nothing lost). rc=42 kills everything through G=40 and only starts leaking at G=48 (two single kills).

Re-index the same table by bite depth, bite = r + rc − dc_pair, and the boundary snaps into focus. Every total-kill cell has bite 30 down to 22 (rc=30 at G=16 and rc=42 at G=40 both sit exactly at 22). Both transitional cells sit at bite = 18 (rc=30/G=24 and rc=42/G=48). Every cell at bite ≤ 14 loses nothing. Why, then, does rc=18 at G=0 — also bite = 18 — kill nothing at all? Bite depth measures how far the disc's edge advances; it does not measure chord width. Advancing the same 18 px, a radius-18 disc cuts a narrow notch and removes little area (ratio 0.354, survivable), while a radius-30/42 disc cuts a wide chord and takes the bud's body with it. So the honest statement is two-part: at bite ≥ 22 the kill is total regardless of disc radius; near bite = 18 there is a transition band where the outcome is decided by chord width and the bud ellipse's random orientation; at bite ≤ 14 only area is taxed. This two-part boundary is a post-hoc summary of the data, not a pre-registered quantity — §5 lists the denser experiment needed to pin it down.

Against the single-host extinction lines of 2026-11-17 (rc=24 total kill at dc≤15; rc=36 at dc≤21): the geometry differs (there the disc direction was randomised, including concentric; here it always bites from the side), so the lines cannot be aligned cell by cell, only in magnitude. Here rc=30 still kills everything at dc_pair=23 — a wider line than the single-host rc=36 line at 21. A side-biting large disc removes the whole facing half of the bud, leaving a thinner crescent than a concentric cover does. The direction of the effect is the same one as always in this series: a bud's solo area is only 3.8× the floor, so any deep cover is extinction, with no intermediate state to land in.

### 3.3 Bloom pairs: the same table, every cell both_correct

All 126 bloom-pair trials end both_correct: lost 0, migrated 0, FP 0. Everything the green disc does to blooms is written in the area ratio, which falls monotonically as G shrinks and rc grows: median 0.496 in the deepest cell (G=0, rc=42), 0.564 at G=8/rc=42, 0.837 even for rc=18 at G=0. The deepest cell deserves a geometric footnote: at G=0, dc_pair=38 < rc=42, so the disc reaches past each bloom's centre — precisely the trigger condition for the petal-island splitting of 2026-11-17 (concentric rc=24 left a largest fragment of 0.170). But a bridge disc passes over the centre *from one side*: it covers the centre and the petal roots on the facing half, while the far-side petal roots stay attached to what remains of the centre, and the flower stays a single contour — fragment count 1 in every trial. "Disc over the centre" by concentric cover and by sideways push are the same words for two different injuries; which one you get is decided by the measured object's internal connectivity (petals joined only at their roots). The 2026-11-17 lesson returns here as a controlled contrast.

End-to-end totals for the whole run: TP 390, FP 0, FN 114 — and the 114 FNs reconcile exactly with the lost bud hosts (54 double kills × 2 + 4 + 2 single kills). Nothing else enters the ledger. A heterochromatic double kill costs a structural error of 2; the same-colour full merge costs 3, because it also bills you a phantom bloom.

### 3.4 Prediction scorecard

- P1 (no merging; shared=0 at G≥8): full hit, and stronger than registered — G=0 is also 0; the disc un-merges even self-touching pairs (§3.1).
- P2 (bud double kills track the single-host extinction line: both_lost ≥0.80 where dc_pair≤21 and rc≥30; zero where the disc cannot reach): full hit. In-condition cells are all 1.000; unreachable cells (dc_pair ≥ r+rc, e.g. rc=18 at G=40/48) are all 0. The measured kill zone is wider than the registered condition: rc=30 still totals at dc_pair=23, rc=42 at dc_pair=35.
- P3 (bloom pairs: no double kill, dominant outcome any_migrated): half hit. both_lost <0.50 holds trivially (it is 0), but the predicted dominant outcome, migration, never occurs — migrated is 0 in every cell; blooms only ever lose area. I extrapolated the concentric-splitting behaviour to the bridge position and got the injury type wrong (§3.3).
- P4 (FP only from host fragments; bloom cells show split-fragment FP; bud cells FP ≤0.2): half hit. The green disc alone is 18/18 invisible and bud-pair FP is identically 0, but bloom FP is also 0 — with no splitting there are no split-fragment FPs. The zero-FP outcome is cleaner than the prediction, not dirtier.
- P5 (bud lost rate monotone non-decreasing as G shrinks and as rc grows): full hit. The post-hoc monotonicity check over all 10 sequences (3 by gap, 7 by radius) finds zero violations at the 0.06 tolerance.
- P6 (double kills symmetric; left/right lost-rate difference ≤0.17): missed, literally. Two of 42 cells exceed the bound, max difference 0.333 — both in transitional cells (rc=30/G=24 and rc=42/G=48), both of the form "one side lost twice, the other never". All 40 total-kill and safe cells have difference exactly 0. In the transition band, which bud dies is decided by the ellipse's random orientation (the bud whose long axis faces the disc gets bitten deeper), and six repetitions can easily produce a 0.333 sampling gap; the registered 0.17 bound left no room for that, so the bound — not the bridge — is what was wrong. Drawing order shows no effect in the total or safe zones, and the two transitional cells lean in opposite directions.

Three full hits, two halves, one literal miss. The three misses share one root: I carried the concentric-cover experience of the single-host study straight over to a side-biting bridge. Change the position, and the injury type changes with it.

## 4. Analysis and trade-offs

Read together, the same-colour and heterochromatic bridge studies close the account on the bridge position itself. Same disc placement, two injury chains: the pink disc merges → crosses the area threshold → both flowers lost plus a phantom (structural error 3, the FP is the merged product); the green disc bites from both sides → small targets vanish outright (structural error 2, FP identically 0). Three judgements transfer to deployment.

First, grade bridge risk by the bridge's colour before its geometry. The same-colour danger band is computed from spacing (2026-11-16: pairs closer than roughly 2rc+8 px must be watched for merging). The heterochromatic band is computed from bite depth: bite = rc − G/2 (the bud radius cancels), so for buds the total-kill zone is G ≤ 2rc − 44 and the transition band sits near bite = 18. Note what cancelled: target size does not set the band's location, only who dies first inside the transition band. An acceptance suite that stratifies by spacing but not by occluder colour will smear two different injury chains into one curve that describes neither.

Second, the heterochromatic double kill is invisible in the ledger. A same-colour merge at least leaves an FP on the books — you can trace the phantom bloom backwards. A green double kill leaves only FNs: the count is short by two, no surplus detection marks the spot, and the inspection frame itself shows nothing (the disc reports nothing, the fragments report nothing). Recall acceptance for small targets must construct occluded samples deliberately and score them separately; the everyday FP/FN distribution will not surface these 114 FNs as anything but "the count ran a little low".

Third, defend the bloom area ledger separately. Under a heterochromatic bridge, bloom counts and labels are perfect while the area ratio falls to 0.496. Any downstream consumer of contour area — this series' scale estimator eats area medians, exactly this kind of input — is fed a systematically low area by one leaf laid between two neighbouring blooms, with no counting alarm anywhere. Area-consuming stages need their alarms pointed at area itself, the same conclusion the single-host underestimation (§2026-11-17) and the common-mode bias (§2026-11-06) reached from other directions.

None of this costs deployment compute: all three are changes to acceptance-sample composition and inspection grading, not to detector parameters.

## 5. Limitations and open questions

- The "bite ≥22 total, 18 transitional" boundary is post-hoc, and the bite sampling is sparse (no measured points between 18 and 22). Its exact position, and whether it moves with bud radius, need a dedicated run: denser sampling across bite 18–22 and a repeat at r=11.
- Only same-type symmetric pairs at the midpoint were measured. Mixed pairs (bloom–bud), offset bridge positions (the same-colour offset case was measured on 2026-11-30; the heterochromatic side is open), and unequal pair sizes may turn double kills into predominantly single kills — unmeasured.
- Blooms were tested only at r=38. A smaller bloom (r=30, solo area around 2400) might split under a sideways push past its centre; "bridge-position blooms never split" is established only for r=38 and this radius set.
- The occluder is one colour (foliage base) and one shape (solid disc), the standing limitation of the series; translucent or textured leaves are unmeasured.
- All evidence is still this simulator: the 22/18 bite numbers and the 0.496 area ratio belong to this pipeline (kernel 7, this colour range, this drawing construction) and must be re-measured on any other detector or on real photographs. What transfers is the structure: a heterochromatic bridge un-merges and double-kills, its boundary is set by bite depth rather than spacing, small-target double kills are ledger-invisible, and side-bitten blooms lose area, not counts.

## 6. References

1. Prior work in this series: Guangyi Zhao, "A Bridge Built, Two Flowers Lost" (2026-11-16) — the same-colour bridge's full-merge curve and the comparison numbers used here; "The Leaf That Covers It Reports Nothing" (2026-11-17) — single-host heterochromatic occlusion, its extinction lines, and the open question this article answers; "Small Buds Never Cross the Line" (2026-12-01) — the r=15 no-bridge direct-merge rate and small-bud bridge outcomes.
2. Code under test: the Bloom-Counter repository, `simulator/generate.py` (`_foliage_background`, `_draw_bloom`, `_draw_bud`, `LEAF_BASE`) and `detector/color_segmentation.py` (`ColorSegmentationDetector`, defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This run's data (archived under `data/` in the project and mirrored with the Chinese version in the tech-deep-dives repository): `2026-12-02-green-bridge-prereg.md` (pre-registration: factor table, ledger definitions, P1–P6), `2026-12-02-green-bridge-bench.py`, `2026-12-02-green-bridge-bench.json` (all 252 trials, four ledgers each) with its `.progress.jsonl`, and `2026-12-02-green-bridge-posthoc.py` / `2026-12-02-green-bridge-posthoc.json` (per-cell outcome distributions, monotonicity checks, prediction scorecard worksheets).

---

Author: Guangyi Zhao. The experimental design, code and data in this article are clean-room work of my own: the scene generator, the detector and the analysis scripts are my own project and hand-written code, all experiments ran locally, and nothing here involves any client information or third-party system.
