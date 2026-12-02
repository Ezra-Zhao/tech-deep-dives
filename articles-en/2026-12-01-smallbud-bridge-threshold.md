# Small Buds Never Cross the Line: The 900 Threshold for Bridged Pairs Only Holds for Large Buds — Below Bridge Radius 12, a Merge Costs a Count, Not a Fake Bloom

Author: Guangyi Zhao
Date: 2026-12-01

## 1. Problem and background

In my 2026-11-16 article, two r=15 buds bridged by a same-colour disc suffered the worst outcome in the series: across 208 full-merge events, the merged contour's area crossed the 900 bloom-classification threshold 100% of the time (minimum 974.0), and every event ended TP 0, FP 1, FN 2 — both buds lost, plus one fake bloom reported. That article closed with an explicit gap: r=15 is the top of the simulator's bud radius range (11–16). At the bottom of the range, r=11, a single bud measures only about 250 in contour area. Do two of them plus a bridge disc still reach 900? If not, the "100% reclassification" result is a large-bud conclusion only, and small-bud bridging stays in a different harm class — a lost count, with no fake bloom attached. This article measures exactly that (preregistration frozen before the main run: data/2026-12-01-smallbud-bridge-prereg.md, predictions P1–P6).

The bench is identical to 2026-11-16, word for word: same foliage backgrounds (seeds 7001–7006), same drawing functions, same bridge disc (solid pink circle drawn at the midpoint of the pair axis, last), same detector defaults (min_area=120, bloom_area_min=900, kernel 7). One variable moves: bud radius. The main arm, bb11, pairs two r=11 buds; a control arm, bb15, re-runs two r=15 buds in the same round as an anchor. Eleven gap levels × six bridge radii × six replicates per cell, 792 trials across both arms.

The headline: **whether a merge crosses the line is governed mainly by bridge radius, not by bridging itself** (inside the critical tier, the per-trial area distribution does the splitting — see §3.1). At r=11, bridges of rc≤9 merge the two small buds into contours of at most 832.5 — never once across 900. rc=12 is the crossing tier (51.1% over). rc=15 reaches 87.0%; rc=18 is 100% (but that disc alone measures 952 — it is a fake bloom by itself, a trivial crossing). Outcomes split cleanly on the area line: the 101 full merges below 900 are uniformly TP 1, FP 0, FN 1 (the merged contour is still labelled bud, gets claimed by one of the two, and only one count is lost); the 128 above 900 are uniformly TP 0, FP 1, FN 2, identical in form to r=15. 101 and 128, with no third outcome in between. The control arm replicates 2026-11-16 in the same run: single-bud median area 453.0, digit-for-digit the published value, and 213 full merges, 100% over the line, 100% of them (0,1,2). (This run's 213 includes 5 direct merges at rc=0; the 2026-11-16 text reported 208 because its count excluded rc=0 direct merges — its raw JSON also totals 213, and this run's per-cell merge rates differ from that JSON by at most 0.0.)

One un-predicted side result: small buds are **easier** to bridge, not harder. Binned by per-side gap g, at g=0 the bb11 full-merge rate is 1.000 against bb15's 0.583; at g=1–2 it is 0.733 against 0.467. The "about 3 px of closing reach per side" rule holds for both radii (both arms are exactly 0 at g≥6), but the transition band sits roughly one tier further out for small buds.

## 2. Method

- Pairs: bud–bud only, symmetric. Main arm r=11 (range floor), control arm r=15 (the 2026-11-16 value). Buds drawn with the simulator's own _draw_bud on its own foliage backgrounds (_foliage_background, seeds 7001–7006, six images), never saved through JPEG.
- Bridge clutter: solid disc, colour pink (147, 20, 255), inside the detector's _petal_mask pink range, same colour family as 2026-11-16; centre at the midpoint of the line joining the two flower centres, drawn last. Radius rc ∈ {0 (no-bridge control), 6, 9, 12, 15, 18}.
- Gap G: edge-to-edge distance by nominal radius (centre distance d=2r+G), over 0, 4, 8, 12, 16, 20, 24, 28, 32, 40, 48. Pair orientation rotates through horizontal, vertical and both diagonals; midpoint jitter ±60 px. Six replicates per cell; full factorial 2 arms × 11 × 6 = 792 trials. RNG seeding identical to the 2026-11-16 script.
- Per-side bridge gap g = G/2 − rc (equal on both sides for symmetric pairs), same definition as before.
- Detection and outcomes: detector defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN). Contour bookkeeping: one contour of area ≥120 containing both flower centres counts as a full merge (merged_both); each flower's correct/migrated/lost follows its contour's label against its true label; end-to-end scoring uses the series-standard greedy centre matching (labels must match, distance ≤ max(38, 1.1r); at r=11 the match radius is 38). Nothing else is in the frame, so every detection is attributed to the pair and the bridge.
- Same-run solo references: single r=11 bud contour areas 263.0/263.0/257.0 (median 263.0); single r=15 bud 459.0/453.0/447.0 (median 453.0, digit-for-digit the 2026-11-16 published value — the replication anchor holds); solo bridge disc areas: rc=6 unmeasurable (below the floor after opening), 9 → 222.0, 12 → 406.0, 15 → 664.0, 18 → 952.0, all identical to the earlier run.

## 3. Measurements

### 3.1 The crossing rate climbs with bridge radius; rc=12 is the crossing tier

bb11 produced 229 full-merge events, by bridge radius:

| rc | Full-merge events | Median merged area | Min–max | Share ≥900 |
|---|---|---|---|---|
| 0 (direct merge) | 7 | 554.5 | 530.0–571.5 | 0.000 |
| 6 | 28 | 642.2 | 567.0–680.5 | 0.000 |
| 9 | 37 | 759.0 | 591.0–832.5 | 0.000 |
| 12 | 45 | 911.5 | 688.5–1012.5 | 0.511 |
| 15 | 54 | 1101.5 | 842.0–1278.0 | 0.870 |
| 18 | 58 | 1328.8 | 1007.0–1571.5 | 1.000 |

The arithmetic checks out first: two small buds sum to about 526 solo; an rc=9 disc is 222 solo; the nominal total is 748 against a measured median of 759.0 — same magnitude after closing fills corners and overlaps are subtracted. At rc=9 even the maximum, 832.5, sits 67.5 below 900: the whole distribution is under the line, not a borderline jitter. At rc=12 the nominal total is 526+406=932, just over the line, so the threshold cuts the distribution in half: median 911.5, crossing share 51.1%, with the 688.5 minimum coming from trials where the disc–bud overlap ate more. The rc=18 figure of 100% needs its discount stated: the disc alone is 952, already over 900, so that tier's "crossing" needs no help from the buds — trivial crossing, the same accounting as §3.4 of the 2026-11-16 article. Once a piece of clutter crosses the classification threshold on its own, its harm stops being a bridging question.

The bb15 control arm, same run: 213 full merges, crossing share 1.000 at every rc tier including rc=0 direct merges, minimum merged area 931.0. Two large buds sum to about 906 solo — already above the threshold before any bridge is added. That is why r=15's P3 was bound to be 100%: not because bridging is strong, but because the starting point sits on the line and every merge only adds.

### 3.2 Outcomes split on the 900 line into exactly two types

Split bb11's 229 full merges by whether the merged area crossed 900:

| Condition | Events | (TP, FP, FN) distribution |
|---|---|---|
| Area <900 | 101 | (1, 0, 1) × 101 |
| Area ≥900 | 128 | (0, 1, 2) × 128 |

Below the line, the merged contour's label is still bud (this pipeline's classification rule is the same 900: contour area ≥900 is labelled bloom, <900 bud — label and area are one quantity, there is no second judgement), its centre sits at the pair midpoint, and its distance to each bud is d/2=(22+G)/2, at most 35 at this design's largest G=48 — inside the 38 match radius, so one bud always claims it: one counted, one lost, no fake bloom. Above the line the label flips to bloom, matches neither bud, and the merged detection itself becomes the FP while both buds are lost — the same form as all 213 bb15 events. The third outcome type seen for bloom pairs in 2026-11-16 (merged centre suspended between the two flowers, claimed by neither, label unflipped) never appears here, because a small-bud pair's centre distance is too short for d/2 to leave the match radius. That confirms the geometry of that third type from the other side: it needs d/2 greater than the match radius, a large-pair phenomenon.

Per-event harm, converted: small-bud pairs at rc≤9 pay a structural error of 1 per full merge (one lost count); at rc≥15 they pay 3 (one fake bloom plus two losses, net count −1); large-bud pairs pay 3 at every tier. Net count error is −1 in both types — once again "the total is off by one, the structure is off by three" — but this time the dividing line is computable in advance, from bud size and bridge radius alone.

### 3.3 Small buds merge more easily: the transition band shifts out by about one tier

Full-merge rates binned by per-side gap g (all rc>0 trials):

| g bin | bb11 (n) | bb15 (n) | 2026-11-16 symmetric pooled line |
|---|---|---|---|
| ≤−1 | 1.000 (186) | 1.000 (186) | 0.987 |
| 0 | 1.000 (12) | 0.583 (12) | 0.667 |
| 1–2 | 0.733 (30) | 0.467 (30) | 0.483 |
| 3–5 | 0.067 (30) | 0.033 (30) | 0.083 |
| ≥6 | 0.000 (72) | 0.000 (72) | 0.000 |

The certain-merge zone (g≤−1) and the zero zone (g≥6) agree across arms; the roughly-3-px-per-side closing reach holds at r=11 too. Inside the transition band, small buds run systematically higher: +0.417 at g=0, +0.267 at g=1–2. Sample sizes, stated plainly: the g=0 bin holds 12 trials per arm, so 0.417 is a 5-trial difference; g=1–2 holds 30, an 8-trial difference. The direction agrees across two adjacent bins and with the total event counts (229 vs 213), so I record it as a measured outward shift of the transition band by about one tier — with the mechanism labelled unproven: a bud is a randomly rotated ellipse with semi-axes between 0.55r and r, and the smaller r is, the larger the relative swing of its actual reach along the pair axis compared with its nominal radius. That explanation has not been isolated in its own experiment and is not stated as a conclusion.

Maximum bridgeable gap (largest G with full-merge rate ≥0.5) is close across arms: at rc=12, bb11 reaches 28 against bb15's 24; at rc=15 and 18 both reach 32 and 40; at rc=6 and 9, bb11 reaches 16 and 20 against 16 and 16. In the 2026-11-16 engineering form, maximum bridgeable G is still about 2rc+4 to 8, with small buds adding about 4 px at mid-size bridges — the same direction as the band shift.

### 3.4 The no-bridge control

At rc=0, direct merges in both arms occur only at G≤4 (bb11: 0.667 at G=0, 0.5 at G=4; bb15: 0.333, 0.5), and intact rates at G≥8 are 1.000 in every tier of both arms — as before: without a bridge, two flowers must come within 4 px before they can merge at all, and the bridge's whole contribution is widening that danger band from 4 px to about 2rc+8. Worth one line of its own: bb11's 7 direct-merge events at rc=0 have merged areas of only 530.0–571.5, nowhere near 900. Two small buds that touch and merge on their own lose one count; they can never become a fake bloom.

### 3.5 Prediction scorecard

- P1 (solo areas: r=11 median inside [200, 320]; r=15 within 10% of 453.0): full hit. Measured 263.0; control 453.0, an exact replication.
- P2 (merge threshold independent of radius: ≥0.90 at g≤−1, =0 at g≥6, cross-arm bin differences ≤0.20): half hit. The first two clauses hold in full; the third fails — g=0 differs by 0.417 and g=1–2 by 0.267, both beyond the 0.20 tolerance. I bet on "the threshold law is radius-independent"; the measurement says the magnitude is, the transition band's position is not.
- P3 (crossing rates: bb15 replicates 100%; bb11 below 50% in rc≤12 cells, =100% at rc=18, total below 100%): half hit. bb15 is 1.000, rc=18 is 1.000, bb11's total is 0.559 — all hold. The rc≤12 clause fails read literally: pooled across rc≤12 it is 23/117=0.197, but the rc=12 cell alone is 0.511, a hair over 50%. The crossing tier is 12 itself, which is also where P6 misses.
- P4 (below-line events uniformly (1,0,1); above-line uniformly (0,1,2)): full hit, and fully clean — 101/101 and 128/128 with no exceptions; bb15's 213 all land in the above-line type.
- P5 (no-bridge control: direct merges only at G≤4; intact ≥90% at G≥8): full hit. Both arms are at intact 1.000 for G≥8.
- P6 (crossing share monotone in rc, with the 50% crossing tier rc* inside (12, 18]): half hit. Monotonicity holds in full (0, 0, 0, 0.511, 0.870, 1.000); the crossing location misses — the share already reaches 0.511 at rc=12, so the crossing interval is (9, 12], one tier earlier than I bet. Same root as P3's miss: estimating the critical tier from nominal area sums (526+406=932), I under-counted closing's net area gain; rc=12's measured median, 911.5, is already on the line.

Three full hits, three half hits, and every miss sits in one place: the critical bridge radius arrived one tier earlier than preregistered (12, not 15). The structural predictions — two outcome types, the no-bridge control, the replication anchor — all held digit for digit.

## 4. Analysis and trade-offs

Three judgements to take away.

First, **bridging risk assessment has to be done per size class**. The 2026-11-16 conclusion "a bridged bud pair costs a structural error of 3" holds only for buds whose size sits near the threshold. The test is ready arithmetic: where the two buds' solo areas sum relative to 900. If the sum is already over the line (r=15: 906), every bridge is compound harm. If the sum falls short (r=11: 526), harm upgrades only when the bridge makes up the difference, and the crossing tier measured here is 12 (disc solo area 406, about half its events crossing). Inspection triage can be graded accordingly — the grading applies to merges that have already happened; the probability of merging is still judged by the gap danger band, as in the second point below. In dense small-bud areas, same-colour clutter of rc≤9 can be booked as count loss when it bridges; rc≥15 is booked as compound harm; rc=12 gets its own pressed-on-the-line tier — about half count loss, half compound harm, and it must not be filed wholesale under either type.

Second, **"easy to merge" and "bad when merged" are two independent axes**. Small buds merge more often (transition band shifted out; 229 events against 213) but pay less per event (1 at rc≤9). Ranking inspection priority by event frequency alone puts the small-bud area first; ranking by total structural error flips the order — and that account can be done directly: bb11's total structural error is 101×1+128×3=485, bb15's is 213×3=639; the arm with fewer events carries the larger total error. The 2026-11-16 danger-band rule (flower pairs closer than about 50 px) applies to both sizes, but grading inside the band has to multiply by the size term.

Third, **the threshold's pressed-on-the-line population includes merge products, not just single targets**. The 2026-11-08 floor-margin article measured the lower tail of single-target areas; this one adds the merged-product distribution: it climbs continuously with bridge radius, and the point where the threshold splits it (rc=12, 51% crossing) is where a distribution meets a line, not a discontinuity in either. Acceptance checks that only ask "is there a fake bloom?" will, at rc=12, draw a result of roughly half crossing, half not (23 of that tier's 45 events crossed) — it looks like random jitter and is actually a distribution pressed on the line. Locating it requires plotting the whole merged-area distribution, not counting crossings.

Costs are as in the previous article: the detector is untouched; the conclusions change bookkeeping for triage and risk assessment — rule changes, no added inference compute (the human cost of changing the process itself is not counted here).

## 5. Limitations and open problems

- Only two radii were measured, r=11 and r=15. The critical bridge radius as a function of bud radius (r=12, 13, 14) was not swept: whether that function is linear or stepped is the most direct follow-up.
- The transition-band shift's mechanism is un-isolated: the ellipse-reach explanation is an unproven hypothesis, and the g=0 bin holds only 12 trials per arm, so the 0.417 difference has a wide confidence interval. A follow-up should densify the transition band.
- Bridge position is still fixed at the midpoint; offset and size were not crossed (2026-11-30 measured offset at r=15). Whether the semi-merge reclassification rate for near-side buds (14.5% at r=15 in that article) rises or falls at r=11 is unmeasured.
- The bridge is a solid single-colour disc; shape is unmeasured, as before.
- All evidence is still from this simulator: 900, 38 and the roughly 3 px per side are numbers of this pipeline (kernel 7, this colour range) and must be re-measured for another detector. What transfers is the structure: under this pipeline's settings, crossing is decided by where merged area sits relative to the threshold, outcomes split into two types on that line, and merge ease and per-event harm are independent axes.

## 6. References

1. Previous work: Guangyi Zhao, "A Bridge Built, Two Flowers Lost" (2026-11-16) — the symmetric-bridge full-merge curve, r=15's 100% P3, and the origin of this article's question; "Offset the Bridge and Only the Far Side Matters" (2026-11-30) — semi-merge reclassification rates for offset bridges; "Raising the Floor by Forty Percent Cost Not One Bud" (2026-11-08) — single-target area distributions against the floor.
2. Code under test: the Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under data/ in this project and mirrored to the tech-deep-dives repository): 2026-12-01-smallbud-bridge-prereg.md (preregistration with factor table, outcome definitions and P1–P6), 2026-12-01-smallbud-bridge-bench.py, 2026-12-01-smallbud-bridge-bench.json (all 792 trials with per-cell summaries), 2026-12-01-smallbud-bridge-posthoc.py and 2026-12-01-smallbud-bridge-posthoc.json (binning, crossing rates, outcome distributions, prediction scorecard worksheets).

---

Author: Guangyi Zhao. All experiments, code and data in this article are the author's own clean-room work: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
