# Mixed Sizes, Same Three Accounts: The Sum Deviation for Unequal Bud Pairs — Totals Carry Over, Per-Side Accounting Only Works in Deep Overlap

Author: Guangyi Zhao
Date: 2026-12-30

## 1. Problem and Background

My 2026-12-21 article decomposed "merged area ≠ two bud areas + bridge-disc area" into three accounts — overlap deduction, closing-fill interaction, opening interaction — an exact identity in pixel accounting, with zero residual across 504 trials. The deviation was systematic, its sign set jointly by gap G and bridge radius rc. But that article named its own gap: every pair tested was symmetric, two buds of the same radius. Real frames rarely pair equal buds. For unequal pairs the overlap must be booked against each bud's own envelope, and whether the three accounts keep their shape and sign partition was untested.

This round fills that gap (pre-registration: data/2026-12-30-hetero-sum-deviation-prereg.md, frozen before the run, predictions P1–P6). Four unequal pairs — (11,14), (11,13), (12,14), (13,14) — with every other factor identical to the earlier bench: rc ∈ {6,…,18}, edge-to-edge gap G ∈ {8,16,24}, 6 repetitions per cell, 504 trials, 426 fully merged. The bridge disc still sits at the midpoint of the line joining the two centres, so, geometrically (ignoring per-draw envelope variation), its distance to each bud centre is identical and the two sides' overlap depths differ only by the radius difference. That is the design's core: in the symmetric bench, a larger radius also meant a larger centre distance (its P6, overlap shrinking with r, was really a centre-distance effect). An unequal pair pins the centre distance inside one pair, so the direction of overlap versus radius can be read cleanly for the first time.

The headline: **at the level of totals, almost every number carries over; at the per-side level, the account only holds in deep overlap.** The three shares are 77.2% / 18.0% / 4.8% (versus 77.4% / 18.0% / 4.6%), median |D_c| is 60.25 (versus 59.5), and the sign crossings do not move (between rc 12 and 14, between G 16 and 24). But the pre-registered bet that the larger bud's side dominates the overlap in ≥80% of individual trials failed: across the 403 fully merged trials with nonzero overlap, the large side wins only 57.6% of the time. The median direction is right — the median difference grows non-decreasingly from 0 to 20 as rc rises, and from 0 to 14.5 as the radius difference grows — but per-trial dominance is largely washed out by the irregular petal-mask envelopes. Only in the deep-overlap subset (G=8 and rc≥14) does the win rate reach 81.9%. The per-side account is a statistical account, not a per-trial one.

## 2. Method

The bench is the 2026-12-21 one: foliage backgrounds from seeds 7001–7006, buds drawn by the simulator's _draw_bud, a pink solid disc (147,20,255) drawn last at the midpoint, and the detector at defaults (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN). G is edge-to-edge (centre distance = r_small + r_large + G). Midpoint jitter depends only on (G, repetition), never on rc. Each trial renders four images — combined, small bud alone, large bud alone, bridge alone — with each bud drawn under the same random seed in the combined and alone renders. Every render records raw/close/open pixel counts at three stages; the combined render also records the full-merge verdict (one ≥120 contour containing both bud centres).

Accounting uses the same two calibres as before: contour calibre D_c = A_merged − S_c, and pixel calibre D_px ≡ −overlap + close_int + open_int (an identity). New this round is the per-side overlap account: ov_small and ov_large are the pixel-wise ANDs of each bud's alone raw mask with the bridge's alone raw mask; I also record the bud–bud overlap ov_AB and the three-way intersection triple, and verify overlap = ov_small + ov_large + ov_AB − triple by inclusion–exclusion on every trial. The main analysis set is the 426 fully merged trials.

Replication anchor first: median alone-bridge contour areas for rc=8/10/12/14/16/18 are 172.0/286.0/406.0/572.0/750.0/952.0, digit-for-digit identical to both the 2026-12-14 and 2026-12-21 articles. The 34 fully merged rc=6 trials all lack an alone-bridge contour (erased below the floor by opening), exactly as expected; they enter pixel accounting only, leaving 392 contour-calibre trials.

## 3. Measurements

### 3.1 Merge rates and the overall deviation: near-identical to the symmetric bench

Full-merge rate falls monotonically with G: 168/168 (100%) at G=8, 151/168 (89.9%) at G=16, 107/168 (63.7%) at G=24, totalling 426/504 — P6 hits. The four pairs merge at near-identical counts (108/108/105/105, out of 126 trials each); at this sample size no effect of the radius difference on merge rates is detectable.

Pixel decomposition over the 426 merged trials (pooled): medians are overlap −56, closing fill +15, opening interaction +6, D_px median −33.5; means are −98.1 / +22.9 / +6.0. By mean absolute share: overlap 77.2%, closing 18.0%, opening 4.8% — against the symmetric bench's 77.4% / 18.0% / 4.6%, a near digit-for-digit match. Contour calibre: D_c median −19.5 (was −18.8), 57.9% negative and 41.8% positive (the remaining 0.3% is a single exactly-zero trial); |D_c| median 60.25 (was 59.5), median relative error 5.52% (was 5.58%), p90 212.5, max 346.5. The Spearman correlation between D_c and D_px is 0.998, and the median paired difference is +29.0 — even the constant calibre offset between contour and pixel accounting is unchanged. Unequal sizes add no new shape to the totals: swap an equal pair for a mixed pair and the sum deviation's size, shares and sign structure all stay put — the one exception is the doubled fringe-overlap ceiling in the nominal no-overlap zone (§3.2), an edge effect rather than a change in the totals' shape.

### 3.2 The sign partition carries over (P2, full hit)

| G | merged n | −overlap med | close_int med | open_int med | D_px med | D_c med |
|---|---|---|---|---|---|---|
| 8 | 168 | −133.0 | +9.0 | +7.0 | −117.0 | −115.75 |
| 16 | 151 | −47.0 | +16.0 | +6.0 | −26.0 | −8.0 |
| 24 | 107 | −13.0 | +34.0 | +5.0 | +28.0 | +45.0 |

Grouped by rc, the D_c median sequence runs +39.75 (rc=8) → +25.0 → +11.0 → −42.25 (rc=14) → −98.5 → −163.0 (rc=18): the crossing is still between rc 12 and 14, and grouped by G still between 16 and 24. Both pre-registered sign zones hit (G=8 median −115.75, negative; the G=24, rc≤12 subset median +56.5, positive, n=35). The fringe overlap in the nominal no-overlap zone (rc ≤ G/2) persists: those 144 trials are counted over all 504 trials (including unmerged ones), and 105 of them have overlap > 0, median 2 px, maximum 20 px (the symmetric bench's maximum was 10). Still negligible in magnitude, but the fringe ceiling doubled for unequal pairs; the source is inferred by magnitude to remain the petal mask extending past its nominal radius, and I did no exclusion sensitivity re-check this round nor located it pixel by pixel. One count to reconcile: 23 of the fully merged trials have overlap exactly 0, which is why the per-side analysis set in §3.4 is 426−23=403 trials.

### 3.3 The closing-fill reversal replicates (P4, full hit)

close_int is positive in 100% of the 426 merged trials (the symmetric bench also scored 100%), and its median falls monotonically with rc: 33 (rc=6) → 29 → 22 → 21 → 15 → 10 → 8 (rc=18), the same shape as the earlier 31→7.5. The opening interaction sits at a median near +5, positive in 99.5% (of 426 trials only 2 are non-positive: one negative, one zero). The earlier article's after-the-fact reading — closing fill measures the state of connection, not the size of the bridge — has now survived as a frozen pre-registered prediction on a different pair composition. It is no longer just a story told about a symmetric bench.

### 3.4 The per-side account: right direction, no per-trial dominance (P3, miss)

The genuinely new question is the split. Inside one pair the centre distance is shared, the larger bud's overlap depth exceeds the smaller's by exactly the radius difference, and its envelope is bigger, so ov_large should systematically exceed ov_small. I pre-registered a per-trial win rate of at least 80%. It missed: of the 403 merged trials with nonzero overlap, ov_large > ov_small in 57.6%, the two are equal in 15.6%, and the small side wins in 26.8%.

The direction is not wrong; the word "per-trial" is. Split by condition, the dominance structure surfaces cleanly:

- By rc: the win rate climbs monotonically from 29.6% at rc=6 to 79.2% at rc=18; the median difference (ov_large − ov_small) climbs from 0 to 20.
- By radius difference: the Δr=3 pair (11,14) wins 70.6% with median difference 14.5; the Δr=2 pairs win 66.7% (11,13; median 8.5) and 54.5% (12,14; median 3); the Δr=1 pair (13,14) wins only 38.0% (n=100 nonzero-overlap trials for that pair — nominally below a coin flip), median difference 0.
- Deep-overlap subset (G=8 and rc≥14, n=72): 81.9% wins, median difference 27.5 — the pre-registered line is met, but only inside this subset.

The mechanism, in hindsight: _draw_bud does not draw circles. Each bud's actual petal-mask envelope breathes by a pixel or two from draw to draw. When the radius difference is 1, or the bridge only just touches (small rc, large G), the geometric difference is a handful of pixels — the same magnitude as the envelope noise — and which side wins a given trial is close to a coin toss. Once the geometric difference reaches tens of pixels (large rc, small G, large Δr), the signal beats the noise. The per-side account is therefore a pooled/grouped-median account: pooled medians ov_small 29 versus ov_large 33 point the way geometry says. But citing it per trial — "this side contributed this much overlap" — in the shallow zone is booking noise as data.

### 3.5 Identities and the per-side cross-check (P1, full hit)

All 504 trials have pixel-decomposition residual exactly 0, and the inclusion–exclusion check agrees on all 504 (maximum deviation 0). To be precise about what this verifies: the decomposition identity is definitional, so a zero residual does not test algebra — it tests the implementation. The four renders are counted independently, with no stage reusing another's numbers, so zero residuals show this independent counting carries no implementation-level error; the inclusion–exclusion check walks a different path (pixel-wise ANDs) and agrees digit for digit with the difference-based accounting, which is the same implementation-level cross-proof. The bud–bud overlap ov_AB never exceeds 2 px, nor does the three-way intersection — at G≥8 the two buds essentially never touch, so ov_small + ov_large reproduces the total overlap to within 2 px and the per-side split is arithmetically clean on this bench. P5 also hits: median |D_c| 60.25 sits inside the pre-registered 30–300 band, and overlap keeps its dominant 77.2% share.

### 3.6 Pre-registration scorecard

P1 (identities): full hit — residuals 504/504 zero, inclusion–exclusion 504/504. P2 (sign partition): full hit — −115.75 / +56.5. P3 (per-side dominance): miss — per-trial win rate 57.6% against the registered ≥80%; its second half, the difference not decreasing with rc, hits (median sequence 0/0/0/1/6.5/11.5/20, no fallback). P4 (closing-fill shape): full hit — 100% positive, medians falling 33→8 with rc. P5 (prescription error): full hit — |D_c| median 60.25, overlap share 77.2%. P6 (merge rate non-increasing in G): full hit — 100% / 89.9% / 63.7%.

## 4. Analysis and Trade-offs

First, the totals-level conclusions port across radius composition unchanged. The symmetric bench's partitioned prescription — the sum overestimates in the overlap-dominated region, underestimates on the closing-fill side, correct by deducting nominal overlap first and then adding fill — needs not one word changed for unequal pairs: shares, crossing lines and error magnitudes are all the same type. That is worth recording in itself: the three accounts' shape is decided by (G, rc) and the state of connection, not by how the two buds' sizes are composed. Change the composition and the accounts do not move.

Second, per-side attribution has an explicit usable domain. To answer "which side does the overlap mostly happen on", check three conditions first — large rc, small G, large Δr. In the deep-overlap subset the win rate is 81.9% with median difference 27.5, and the per-side account is usable. In shallow overlap or at Δr=1, the win rate hugs or drops below a coin flip, and per-side numbers may only be reported as pooled medians, never cited per trial. This is the same lesson this series keeps relearning in new clothes: a quantity that holds at pooled level does not thereby hold per instance (the 2026-10-29 guard's pooled perfection against its per-scene failures was the same lesson).

Third, no new risk accrues to the area back-calculation prescription. Unequal pairs show the same |D_c| magnitude and sign structure as equal pairs, so the 2026-12-14 prescription's error structure stands for mixed sizes too (by the 2026-12-21 conversion — the bridge-area table's slope near the crossing is about 60 per bridge-radius unit, so the |D_c| median of 60.25 is ≈ 1 bridge-radius unit, degrading with rc outside the working zone). The one bookkeeping habit that must change: if a prescription needs the overlap split by side — say only one bud's alone area is measurable and the other side's overlap must be estimated — a shallow-zone per-side estimate must carry the qualifier "± envelope noise, not reliable per trial"; only the deep zone may be used directly.

## 5. Limitations and Open Questions

- Radius differences only reach Δr ≤ 3. Whether still larger pairings (say 11 with 18) make per-side dominance hold even in the shallow zone, and whether the totals' shares stay the same type, is untested.
- The bridge is fixed at the midpoint. Combining an offset bridge (the 2026-11-30 bench's calibre) with unequal radii — how the per-side account interacts with "full merging is decided by the far side" — is untested, and is the most natural next question for the per-side account.
- Envelope noise is attributed by magnitude only (each bud's envelope breathing by a pixel or two); I did not directly measure the distribution of each alone mask's effective envelope radius, and no quantitative noise model (geometric difference versus envelope noise) was built for the win rate.
- The nominal no-overlap zone's fringe ceiling rose to 20 px (from 10); the source is still inferred by magnitude to be drawing fringe, not located pixel by pixel to one bud's envelope.
- All evidence is still this simulator's: 900, the bridge-area table and the three accounts' magnitudes are numbers of this pipeline (kernel 7, this colour range, this drawing function). What transfers is the method and the usable-domain criterion, not the numbers themselves.

## 6. References

1. Earlier work in this series: Guangyi Zhao, "The Merged Area Is Not the Sum of Its Parts" (2026-12-21) — the three-account decomposition, the sign partition, and the untested unequal-pair item in its §5 that this article takes up; "How the Critical Bridge Radius Moves with Bud Radius" (2026-12-14) — the bridge-area table used as the replication anchor; "The Bridge Disc Is Off-Centre and Full Merging Answers Only to the Far Side" (2026-11-30) — the offset-bridge calibre, source of the next question in §5.
2. Code under test: the Bloom-Counter repository — simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7).
3. This round's data (archived under data/ in the project and mirrored with the Chinese version in the tech-deep-dives repository): 2026-12-30-hetero-sum-deviation-prereg.md (pre-registration with the factor table, per-side definitions and P1–P6), 2026-12-30-hetero-sum-deviation-bench.py and bench.json (all 504 trials with three-stage pixel counts, the three accounts and the full per-side overlap ledger), 2026-12-30-hetero-sum-deviation-posthoc.py/.json and posthoc2.py/.json (grouped medians, shares, per-side win rates and pre-registration verdicts recomputed from the raw values).

---

Author: Guangyi Zhao. The experiment design, code and data in this article are clean-room work of my own: the scene generator, detector and analysis scripts are my own project and hand-written code, the experiments ran only on my own machine, and no client information or third-party system is involved.
