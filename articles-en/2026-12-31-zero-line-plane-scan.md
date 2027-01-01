# The Zero Line Walks Off the Grid at Gap 28: A Full (G, rc) Scan of the Sum-Deviation Sign Map

Author: Guangyi Zhao
Date: 2026-12-31
Subject: Bloom-Counter merged-area accounting — dense (gap, bridge-radius) plane scan of the sum deviation D_c, its zero line, and a work-area-weighted error distribution, pre-registered

## 1. Problem and background

The 2026-12-21 article in this series left an unfinished map. I had measured the deviation D_c between a merged contour's area and the sum of its parts (two buds plus the bridge disc), decomposed it into three exact pixel accounts — overlap deduction, closing-fill interaction, opening interaction — and shown that its sign is set jointly by the edge-to-edge gap G and the bridge radius rc: grouped by rc, the median crossed zero between 12 and 14; grouped by G, between 16 and 24. But those were two slices, not the plane: G took only three values (8/16/24) and rc only seven. What the interior of the plane looks like, whether the zero line is straight or bent, and where it disappears were all unknown. The prescription error in that article was also an equal-weight grid number, while real scenes do not visit every G equally often.

This run fills the pre-registered grid (data/2026-12-31-zero-line-plane-prereg.md, frozen before the run, predictions P1–P6): G from 4 to 40 in ten steps, rc from 6 to 18 in steps of 1, symmetric bud pairs of radius 11–14, six repetitions per cell — 3,120 trials, 2,046 fully merged. Three headline results, each against my pre-registered bets:

First, **the zero line lives only on the left half of the plane**. For G≤24 it is real and strictly rising — rc0 moves from 8.60 at G=8 to 16.09 at G=24. For G≥28 every cell median is positive out to rc=18: within this grid the line exits through the right edge between G=24 and G=28 (whether it exits or fades just outside needs rc>18 data; I record only the exit). At the other end, G=4 is negative everywhere, from −15.8 at rc=7 to −379.2 at rc=18.

Second, **my bet on the line's position was wrong at the near end**. P3 predicted rc0(8)∈[10,14], extrapolated from the earlier by-rc slice. Measured: 8.60. Grouped slices mix G values, and the high-G positive deviations dragged the apparent crossing almost 4 bridge units to the right. Per-G, the line sits much further left at small gaps than anyone had reason to expect from the slices.

Third, **weighting changes the sign account, not the magnitude account**. Weighted by the simulator's own placement geometry, the share of positive D_c rises from 57.0% to 63.2% and the weighted mean from −15.6 to −2.0 — "the sum underestimates the merged area" is more common in the work area than the grid suggests. But the weighted median of |D_c| is 57.0, the same as the unweighted figure to reporting precision. What shrinks is the tail: weighted p90 falls from 168.2 to 141.0.

## 2. Method

The bench is the 2026-12-21 bench verbatim: foliage backgrounds (seeds 7001–7006), buds drawn by the simulator's _draw_bud, a pink solid disc (147,20,255) drawn last at the midpoint of the pair, detector defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN). G is the edge-to-edge distance (centre distance = 2r + G). Midpoint jitter depends only on (G, repetition), never on rc. Each trial renders four images — combined, bud A alone, bud B alone, bridge alone — with identical per-bud seeds across renders, and records raw/close/open mask pixel counts per render plus the fully-merged verdict (one ≥120 contour containing both centres).

Contour account: D_c = A_merged − S_c, where S_c is the sum of the three alone contourAreas; when the bridge-alone contour does not exist, the trial has no contour account (all 79 fully merged rc=6 trials here, exactly as in 2026-12-21) and enters only the pixel account. Pixel account: D_px ≡ −overlap + close_int + open_int, an identity whose residual must be zero per trial. Zero-line rule, frozen in the pre-registration: for each G, take the sequence of D_c medians over rc; rc0(G) is the linear-interpolated sign crossing; an all-positive or all-negative sequence is recorded as "no crossing".

Weighting method, also frozen (method only, no numbers presumed): replicate the simulator's own placement geometry (_place rejection sampling, any two centres at least r_i+r_j+8 apart) over 400 scenes without rendering, record every bud–bud edge-to-edge G, keep only the bridgeable band G∈[8,44], bin it in width-4 bins to get conditional weights w(G), and compute weighted statistics over the fully merged trials, reported next to the equal-weight grid numbers. This distribution is the simulator's placement geometry, not a field-photo spacing distribution — the caveat returns in §5.

Replication anchor first: the sub-grid G∈{8,16,24} × rc∈{6,8,…,18} was checked against the published 2026-12-21 numbers on 21 items (per-G D_c/D_px medians, per-rc |D_c| medians, pooled medians, six bridge-alone area medians): **21/21 exact**. Cells outside the anchor (G=4, G≥28, odd rc) run on the same bench and code path but are not covered by that check, and I treat them as new territory when reading them.

## 3. Measurements

### 3.1 Merge rate: the right half of the plane loses its samples first

The fully-merged rate falls monotonically with G, never stepping back: 100% at G=4 and 8, 98.1% at 12, 91.3% at 16, 79.8% at 20, 66.7% at 24, 51.3% at 28, 37.2% at 32, 21.8% at 36, and 9.6% at 40 (30 of 312 trials). P4 hit in full. This sets how the right half must be read: the larger G, the more the surviving merged trials are a screened minority — at G=28 the rc≤9 cells are all empty, at G=40 only rc≥15 has any merged trials at all (2/5/10/13 across rc=15–18). Median sequences on the right start mid-way and rest on few trials.

### 3.2 The zero line: five crossings, then out

D_c medians by G (odd rc plus rc=18; "—" is either the rc=6 contour gap or an empty cell):

| G | rc=7 | 9 | 11 | 13 | 15 | 17 | 18 | rc0(G) |
|---|---|---|---|---|---|---|---|---|
| 4 | −15.8 | −63.0 | −125.8 | −191.5 | −270.5 | −338.5 | −379.2 | none (all negative) |
| 8 | +26.5 | −6.2 | −56.8 | −114.5 | −193.5 | −261.5 | −303.0 | 8.60 |
| 12 | +41.5 | +19.5 | −20.5 | −71.5 | −138.2 | −196.8 | −231.0 | 9.94 |
| 16 | +49.5 | +44.5 | +20.5 | −19.2 | −77.5 | −135.8 | −167.0 | 12.25 |
| 20 | +53.8 | +53.5 | +47.0 | +24.2 | −18.8 | −64.2 | −96.2 | 14.26 |
| 24 | — | +56.5 | +57.5 | +49.8 | +14.2 | −20.2 | −47.5 | 16.09 |
| 28 | — | — | +58.5 | +60.5 | +51.0 | +26.8 | +8.0 | none (all positive) |
| 32 | — | — | +41.0 | +66.0 | +60.0 | +56.8 | +40.5 | none (all positive) |
| 36 | — | — | — | +61.5 | +60.0 | +68.8 | +65.5 | none (all positive) |
| 40 | — | — | — | — | +48.8 | +65.2 | +66.0 | none (all positive) |

The five crossings — 8.60, 9.94, 12.25, 14.26, 16.09 — rise strictly, with successive increments 1.34, 2.31, 2.01, 1.83: over the segment where it lives, the line is close to a straight slope of about 0.47 (Δrc0/ΔG ≈ 7.49/16; a descriptive summary of five points, not an extrapolation licence). Then it stops. At G=28 the sequence still points down but ends at +8.0; at G=32/36/40 the medians plateau between +40 and +69. Extrapolating G=28's tail slope puts a crossing near rc≈19–20, outside both this grid and the bridge-alone area table; I record the extrapolation as such, not as a measurement.

Why the line exits, in the three accounts (post-hoc per-rc split for G≥28, same raw data): at G=28 the overlap median grows with rc from 0 (rc=10) to 51.0 (rc=18) while close_int falls from 46.0 to 22.5 — in pixel terms the two nearly cancel by rc=18, and D_c's remaining +8.0 is partly held up by the roughly +29 systematic gap between the contour and pixel accounts. At G=36/40 the picture is cleaner: overlap stays at 4.0/0.0 even at rc=18 while close_int sits near +50, so closing fill dominates outright. "Exit" is fill dominance at the far end, and a three-way stand-off at G=28 — not one mechanism everywhere.

### 3.3 The three accounts across the plane

Grouped by rc (pooled): the overlap median rises monotonically from 7 at rc=6 to 122.5 at rc=18; close_int eases from 27 down to 12 with three small upticks (about +1 at rc=9, 11, 14). Grouped by G the two accounts trade places: overlap medians collapse from 201.0 at G=4 to 0.0 at G=40 while close_int climbs from 6.0 to 52.0. The zero line is exactly the contour where these two surfaces trade dominance, and it exits at G≥28 because the overlap surface has already hit the floor there while the fill surface is still rising. P5 scores half: overlap monotonicity hit; close_int's "at most one fallback" missed (three upticks, each only 1–3 pixels, trend down but not strictly monotone).

Shares are the same shape as in 2026-12-21: mean absolute shares across the plane are overlap 74.7%, closing fill 20.2%, opening interaction 5.1% (was 77.4/18.0/4.6). The pooled D_c median is −0.5 and the pooled |D_c| median 60.0 — a pooled median near zero only says positives and negatives are nearly balanced; per G, the |D_c| medians run 162.8 (G=4), 96.5, 63.5, 51.8, 48.0 (bottoming at G=20), 49.5, 53.5, 58.0, 64.3, 63.5 (G=40). No row is anywhere near zero.

### 3.4 Weighting: the sign account moves, the magnitude account does not

The placement geometry first gives a background number: of 82,024 bud pairs across 400 scenes, only 1.04% have edge-to-edge G inside the bridgeable band [8,44]; per bud, 19.5% have a nearest neighbour within 44, and the median nearest-neighbour G is 90.6. In the simulator's actual work area, sum deviation is a topic for about one bud in five; the rest are too far apart to merge at all. Inside the band, the conditional weights w(G) rise with G (4.7% at bin 8, 10.9% at 24, 20.6% at 40; note the edge bins are uneven — the 8-bin is effectively 2 wide, the 40-bin 6 wide, as frozen in the pre-registration and disclosed here).

Applying those weights to the 1,679 fully merged trials with G∈[8,40] splits the answer in two:

- The sign account moves: positive share 57.0% → 63.2% (+6.2 points), weighted mean −2.0 against the unweighted −15.6. Large-G pairs are commoner in the work area, and large G is fill-dominated, positive-D_c territory — the equal-weight grid over-represents the near-gap overlap region and with it the frequency of "the sum overestimates the merged area".
- The magnitude account does not: the weighted |D_c| median is 57.0, identical to the unweighted value at reporting precision; per rc, weighted and unweighted medians track within 3.5 up to rc=14 and separate only at rc=17/18 (68.5/68.0 against 73.8/82.3). What weighting actually trims is the tail: p90 falls from 168.2 to 141.0 — deep-overlap extremes are rarer in the work area than on the grid.

P6 scores half: the positive-share shift hit (≥3 points), the predicted ≥5 shift in the |D_c| median missed (measured difference 0.0). I had expected weighting to move the typical error as well; it moved only the sign mix and the tail.

### 3.5 Pre-registration scorecard

P1 (identity and replication) full hit: residuals zero in all 3,120 trials, replication 21/21 exact. P2 (monotone zero line) half: the five crossings rise strictly, but G=28/32 were predicted to cross exactly once and did not cross at all — the line had already exited. P3 (crossing positions) half: rc0(24)=16.09 inside [13,17]; rc0(8)=8.60 outside [10,14]. P4 (merge rate) full hit: monotone in G, 9.6% at G=40, 100% at G=4. P5 (account shapes) half, as above. P6 (weighting) half, as above.

## 4. Analysis and trade-offs

First, **prescription corrections are now per-G; a single global crossing point is retired**. The 2026-12-21 "crossing between rc 12 and 14" was a G-pooled reading and holds only near G=16 (rc0=12.25). At G≤12, using 12–14 as the sign boundary flips the judgment across rc 9–12, where D_c is already negative. The corrected reading is the measured line itself: 8.6 at G=8, 9.9 at 12, 12.2 at 16, 14.3 at 20, 16.1 at 24; treat G≥28 as positive-deviation territory throughout rc≤18, and G=4 as negative throughout.

Second, **the exit overturns the "larger gap, safer deviation" intuition** (this and every prescription here is limited to this pipeline and the rc≤18 grid, with right-half numbers drawn from merge-screened samples). The earlier picture bottomed at G=20 (|D_c| median 48.0). The completed grid adds the second half: beyond that, |D_c| climbs back to 53.5–64.3 and plateaus with a fixed positive sign and no crossing — far-gap deviation is not smaller, it is a one-way underestimate of about +55 to +65. A sum-based back-calculation at far-gap working points should book that as a fixed correction instead of hoping some rc cancels it.

Third, **the net effect of weighting is a sign-probability shift, from roughly even to roughly 60/40 toward underestimation**. If a sign must be bet without knowing G, "the sum underestimates" is the better bet in the work area (that is a sign hit-rate statement, not a full prior, and it prices in nothing about the cost of being wrong — for magnitudes use §3.4's median and tail). The typical error magnitude, median 57.0, survives the change of weights untouched, so grid-based error tables remain usable; only the allowance for extremes should be trimmed one notch, per the weighted p90.

## 5. Limitations and open problems

- The weights come from the simulator's own placement geometry (a _place replication whose random stream is not the full rendering stream), not from real field photographs. If real bud spatial clustering differs from rejection sampling, w(G) and every weighted conclusion must be recomputed. The unconditional numbers (median nearest-neighbour G 90.6, 19.5% inside the band) are likewise simulator-only.
- The right half of the plane is merge-screened: G=36/40 rest on 68/30 fully merged trials from large-rc cells only. Those medians describe the minority that can merge, not all pairs at that G; the selection effect is not separately modelled.
- The exit point between G=24 and 28, and any G=28 crossing beyond rc=18, are extrapolations, not measurements; the rc grid stops at 18 because the bridge-alone area table does, and extending it is a prerequisite for chasing the line further.
- G=4 lies below the simulator's minimum placement gap of 8; it was measured to complete the plane's shape, carries no work-area weight, and serves only to show the line is absent beyond the left edge as well.
- The decomposition is still a pixel-account identity; the roughly +29 gap between the contour and pixel accounts has never been split among the three accounts in contour terms — the same debt carried over from 2026-12-21, still unpaid.
- Everything here is this simulator: the line's position, slope and exit are numbers of this pipeline (kernel 7, this colour range, this drawing function). Transfer beyond this pipeline is unverified; what the method offers is the approach — complete the grid before talking about a zero line, and report the unconditional share before the conditional distribution.

## 6. References

1. Prior work in this series: Guangyi Zhao, "The Merged Area Is Not the Sum of Its Parts" (2026-12-21) — the three-account decomposition, the grouped crossing readings, and the §5 open problem this article takes up; "Do the Three Accounts Still Hold for Unequal Pairs?" (2026-12-30) — the same decomposition replicated on hetero-radius pairs (shares 77.2/18.0/4.8).
2. Code under test: Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud, _place, generate_image) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This run's data (project data/ directory, synced with the Chinese version to the tech-deep-dives repository): 2026-12-31-zero-line-plane-prereg.md (pre-registration: factor table, zero-line rule, weighting method, P1–P6), 2026-12-31-zero-line-plane-bench.py and 2026-12-31-zero-line-plane-bench.json (all 3,120 trials with per-stage pixel counts, the three accounts and the contour account), 2026-12-31-g-distribution.py and 2026-12-31-g-distribution.json (the 400-scene placement-geometry G distribution and weights), 2026-12-31-zero-line-plane-posthoc.py and 2026-12-31-zero-line-plane-posthoc.json (zero line, grouped medians, replication checks and weighted statistics recomputed from the raw values).

---

Author: Guangyi Zhao. The experiment design, code and data in this article are clean-room, self-produced work: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my machine, and no client information or third-party system is involved.
