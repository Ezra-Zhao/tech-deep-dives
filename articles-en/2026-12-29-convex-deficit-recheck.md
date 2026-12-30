# The Convex Deficit Did Not Side With the Bridge: Rechecking the Closing-Fill Mechanism — the Global Deficit Rises With Bridge Size, the Neck Corridor Falls

Author: Guangyi Zhao

## 1. Problem and background

The 2026-12-21 paper in this series decomposed the merged-area sum deviation into three accounts, and its closing-fill account carried a post-hoc explanation. The fill interaction term close_int fell monotonically with bridge radius rc (medians 31 down to 7.5), and the mechanism I wrote down was: the bigger the bridge disc, the more it fills the neck concavities itself, leaving less for the closing operation to fill. That sentence was never measured directly — it was inferred from the shape of close_int. What the neck concavities themselves look like, and how they move with rc, was conjecture. A second post-hoc explanation from the same paper (the opening interaction is always positive because a merged body resists erosion better than small separate contours) was equally untested.

This round runs that recheck (pre-registration: data/2026-12-29-convex-deficit-prereg.md, frozen before the run, predictions P1–P7). The bench is identical to 2026-12-21 by construction: 504 trials (bud radius r ∈ {11,12,13,14}, bridge radius rc ∈ {6,8,10,12,14,16,18}, edge-to-edge gap G ∈ {8,16,24}, 6 repetitions per cell), 431 fully merged. The only new measurements are the convex-hull deficit of the combined mask (filled-hull pixels minus mask pixels) and neck concavity geometry (convexityDefects), reconciled trial by trial against close_int.

The conclusion comes in two halves. **The global convex deficit does not verify the post-hoc explanation — it rises with rc, it is composition-sensitive, and within a single gap row it can jump by two orders of magnitude. Restrict the deficit to a neck corridor, however, and the mechanism holds: in every gap row the corridor deficit falls net as rc grows (−62%, −54% and −23% by row), and the corridor deficit drop accounts for the closing fill almost exactly (it equals close_int at every grouped median, Spearman ρ=0.9994).** "The bridge fills its own neck" is true, but only in a neck-local accounting; as a proxy for the neck, the global deficit is drowned by the buds' own petal geometry. Of the seven pre-registered predictions, three hit, one half-hits, and three miss — and the three misses are exactly the ones bet on global measures. That pattern is itself the result most worth keeping.

## 2. Method

Rendering, seeds, draw order and detector parameters (min_area=120, bloom_area_min=900, kernel 7, CLOSE then OPEN) are verbatim those of the 2026-12-21 bench, so close_int / open_int / overlap / merged_both can be reconciled trial by trial against that paper's raw data (pre-registered as P7). Each trial renders four images (combined, each bud alone, bridge alone), each recording raw / close / open stage masks.

New measurements (frozen before the run): convex deficit = filled convex hull of all external contour points, in pixels, minus mask pixels; for the combined image, deficits at all three stages and the drop deficit_drop = deficit_raw − deficit_close; the share of pixels added by CLOSE (present in close, absent in raw) that fall inside the raw hull; convexityDefects of the largest raw contour (defect count, depth sum, max depth — defined only when the raw mask has exactly one connected component); and the sum of the three alone renders' raw deficits, alone_def_sum, as a control. The main analysis set is the 431 fully merged trials.

One further measure is **post-hoc exploration** (not pre-registered, and labelled as such in the text and the data files): the neck-corridor deficit. The corridor is the band of pixels whose projection falls within the segment joining the two bud centres and whose perpendicular distance to that segment is at most rc+7; the corridor deficit counts combined-mask deficit pixels inside it, at raw and close stages, their difference being neck_drop. This exploration was designed only after the global measures missed; its width parameter (+7, the kernel size) received no sensitivity scan, and its conclusions are reported at exploratory grade.

## 3. Measurements

### 3.1 Replication anchor: 504/504 trial-exact (P7 hit)

This round's close_int / open_int / overlap / merged_both match the 2026-12-21 raw data on all 504 trials, with the same 431 fully merged. The bench replication holds; every old-versus-new comparison below is on identical geometry.

### 3.2 The global convex deficit rises with rc (P1 miss)

Grouped by rc over the merged set — a grouping whose composition widens with rc, so the sequence mixes composition change with any shape response — the deficit_raw medians run 3509 (rc=6), 3662, 3603.5, 4872, 7136, 7252.5, 7992.5 (rc=18) — five rises in six steps, the opposite of the pre-registered "non-increasing". The control tells the same story: alone_def_sum medians rise from 6857 to 16343 over the same range, and the ratio of combined deficit to alone sum falls from 0.98 (rc=6) to 0.54 (rc=18). Of P2's two endpoint tests, the rc=18 side hits (<1.5) and the rc=6 side misses (predicted >2) — a half-hit. The falling ratio is real, but it does not mean "the neck got filled": the denominator simply grows faster than the numerator.

Within a single gap row the global deficit is less stable still. In the G=16 row its median is 329 at rc=6 and 10167 at rc=8 (the merged subsets differ sharply — at rc=6 only 11 trials merge, most of them deep-overlap configurations), then wanders between 6500 and 7300. In the G=8 row it is roughly flat (7106–7496) and rises only at rc=18 (8222.5). The global deficit responds to subset composition far more strongly than to rc: it measures the convexity of the whole merged body — petal serration, the angle between the two buds, overlap depth — with the neck's few hundred pixels as a minor term (corridor share in §3.5).

### 3.3 Direct neck geometry is drowned too (P5 miss)

convexityDefects is defined only when the raw mask has one connected component, and only 131 of 431 merged trials (30.4%) qualify — in the rest, the raw stage consists of 2–5 components (petal fragments and an unconnected bridge), and it is the closing operation that joins them. That composition fact is worth recording on its own: most "fully merged" outcomes are not connected shapes at raw stage; morphology connects them.

On the measurable 131, the defect depth sum by rc runs 19.25, 17.29, 21.63, 23.30, 22.59, 22.11, 24.71 — three rises, three falls, no monotonicity — and the median defect count is 14 (interquartile range 12–15, full range 9–19 over the 131 trials) against a pre-registered ≤3. The petal edges contribute a dozen shallow defects; the two neck defects are in there, uncountable. On this petal geometry, "direct" neck geometry is not a pure measure either.

### 3.4 The fill reconciliation: an identity's edge, measured (P3, P4 hit, with one self-imposed caveat)

close_int against deficit_drop gives Spearman ρ=0.9992 (pre-registered line 0.85), and deficit_drop / cd_comb (the combined image's own CLOSE increment) has median exactly 1.0, with p10 and p90 both 1.0. But the bookkeeping must be stated plainly: deficit_drop ≡ cd_comb − Δhull is an algebraic identity, and this round measures Δhull (the change in filled-hull pixels across CLOSE) to be **zero in all 431 merged trials** — closing never changes the convex hull of these merged shapes (the unmerged 73 trials are outside the analysis set) — while the alone renders' combined CLOSE increment cd_alone is 0 in 78.4% of trials and 1 in the rest. Hence deficit_drop minus close_int lands in {−1, 0, 1}, exactly 0 in 78.4% of trials. Most of P3's "reconciliation" is therefore the identity operating once its empirical conditions hold; the genuinely empirical content is the two conditions themselves — hull invariance, and alone renders essentially untouched by closing. In a pipeline where those hold, the fill can be read straight off the deficit change without rendering the alone references. That is a transferable point, with the conditions to verify first.

P4 is purely empirical: CLOSE adds 9777 pixels across the merged set, and 100.0% of them (pooled pixel count) fall inside the raw convex hull — on these shapes, closing only fills concavities and never grows the hull. A side note on the opening account: the median share of OPEN-removed pixels falling in the close-stage deficit zone is 0.0 — removal happens along solid-region edges, not in deficit zones. The 2026-12-21 "merged bodies resist erosion" explanation gains only this location fact and remains unverified.

### 3.5 Post-hoc exploration: inside the neck corridor, the mechanism holds

Filtering deficit pixels to the neck corridor changes the picture completely (exploratory, not pre-registered):

| G | rc=6 | rc=8 | rc=10 | rc=12 | rc=14 | rc=16 | rc=18 |
|---|---|---|---|---|---|---|---|
| 8 | 314.0 | 321.0 | 258.0 | 185.5 | 142.5 | 127.0 | 120.5 |
| 16 | 313.0 | 450.0 | 416.5 | 324.5 | 259.5 | 223.5 | 207.0 |
| 24 | — | 368.0 | 339.0 | 415.0 | 389.0 | 333.5 | 321.0 |

(Median corridor deficit over each cell's fully merged trials; G=24 at rc=6 has no merged trial.)

In every gap row the corridor deficit falls net from the small-bridge end to rc=18: G=8 from 314 to 120.5 (−62%), G=16 from its 450 peak to 207 (−54%), G=24 from 415 to 321 (−23%). The small-bridge end has a plateau or slight rise (near rc=8 in the G=8 and G=16 rows, near rc=12 in G=24): when the bridge first reaches across, it creates a fresh crescent of deficit along its own edge before further growth nets out as filling. This is compatible with close_int peaking at the smallest rc and decaying afterwards — the fill peaks at "just connected", while the self-fill effect overtakes the crescent increment only once the bridge is deeper.

The reconciliation lives in the corridor too: neck_drop against close_int gives Spearman ρ=0.9994, and the grouped medians of the two agree at every rc (31/24/23/23/14.5/9/7.5 in both columns). Trial by trial, neck_drop equals the global deficit_drop in 80.7% of trials, with the absolute difference's p90 at 1 pixel. Two scope notes on this correlation: the corridor accounting covers the same 431 merged trials with no trial dropped, and unlike the global drop of §3.4 the corridor drop is not an algebraic identity of close_int — the corridor is a spatial restriction, so the near-equality is empirical. In other words, nearly all the deficit that closing removes sits inside the neck corridor — even though the corridor deficit is only about a tenth of the global deficit stock (median share ≈0.10 at rc≤12, less at larger rc). The stock is petal-dominated; the flow is the neck's. That is this round's cleanest sentence about the fill.

### 3.6 The gap direction (P6 miss)

Grouped by G, deficit_raw medians are 7275 (G=8), 3972 (G=16), 5111.5 (G=24) — not monotone; P6 misses. In the global accounting the gap direction is likewise drowned by composition (G=8 merges at 100%, so its subset is not comparable to the other rows'). In the corridor accounting the gap direction agrees with close_int: at fixed rc the corridor deficit grows with G (at rc=18: 120.5 / 207 / 321) — a wider gap means a deeper neck and more to fill, the same direction as the fill's rise with G in the 2026-12-21 paper. This sentence rests on the post-hoc exploration and is graded accordingly.

### 3.7 Pre-registration scorecard

P1 (global deficit non-increasing in rc): miss — five rises in six steps, +128% overall. P2 (deficit-ratio endpoints): half — 0.54 at rc=18 hits <1.5; 0.98 at rc=6 misses >2 (the combined deficit never much exceeded the alone sum, consistent with the alone renders' own petal deficits being large). P3 (fill reconciliation): hit — ρ=0.9992 ≥ 0.85, ratio median 1.0 inside [0.5, 1.5]; with the identity caveat of §3.4. P4 (added pixels inside the hull ≥80%): hit — 100.0%. P5 (neck defect monotonicity and count): miss — depth sum non-monotone, defect count median 14 against ≤3 (partly a measure-usability and subset artifact, unlike the composition-driven P1/P6 misses). P6 (global deficit non-decreasing in G): miss — 7275 / 3972 / 5111.5. P7 (replication): full hit — 504/504.

## 4. Analysis and trade-offs

First, verifying a post-hoc mechanism starts with asking whether the measure points at the place the mechanism lives. The 2026-12-21 explanation is about the neck; this round's two most convenient global measures (convex deficit, convexity defects) measure the whole shape — and a bud is not a disc: its petal mask carries thousands of pixels of convex deficit and a dozen shallow defects of its own, so a few hundred neck pixels are structurally outvoted in any stock measure. Three global predictions missed, the local (corridor) accounting is clean: that contrast is itself the methodological result. For an independent check of a morphology mechanism, aim the measurement window at where the mechanism happens first; global shape statistics can corroborate, they cannot adjudicate.

Second, "the bridge fills its own neck" holds in corridor accounting, but its active range is the middle-to-large bridge segment. At the small end the corridor deficit plateaus or rises slightly (the crescent increment); only past rc≈10–12 does it fall net. A prescription that budgets fill by rc (for instance, reserving fill allowance) should carry that non-monotone segment: the allowance peak is not at the smallest bridge but at the just-connected one — which is not exactly where close_int itself peaks (rc=6), because close_int is a flow (how much got filled this pass) and corridor deficit is a stock (how much remains unfilled). The two peaks being offset is consistent with this flow-versus-stock reading — an interpretation, not a separately measured result.

Third, the transferable reading of the fill: in a pipeline where closing does not move the convex hull and the separate parts are essentially untouched by closing, close_int equals the deficit drop (±1 pixel), and the drop sits almost entirely in the neck corridor. Applying that equality without verifying the two conditions is mistaking an identity for an empirical law — this round's empirical contribution is precisely measuring the conditions (Δhull identically 0, cd_alone ≤1).

Fourth, the opening-interaction explanation is still open. This round measured only where removed pixels sit (not in deficit zones); "merged bodies resist erosion" needs a per-part removal account — whose pixels get removed, and whether the same pixels survive in the alone renders — which was not run. It stays unverified, and its measurement design goes on the topic queue.

## 5. Limitations and open problems

- The corridor accounting is post-hoc exploration: its width (rc+7) and projection window were chosen after the global measures failed, with no parameter sensitivity scan and no replication on fresh data. "It holds in the corridor" is currently an exploratory conclusion on one dataset; promoting it needs a pre-registered re-run (which can be designed jointly with the unequal-radii sum-deviation scan).
- The rc-grouped global medians carry composition confounding: the merged subset widens with rc to include more large-G trials, so §3.2's overall rise mixes composition change into the shape response. The within-G sequences in §3.2 and §3.5 are the cleaner reads; the global sequence is reported as shape description, not mechanism evidence.
- convexityDefects covers only the 131 raw-single-component trials (30.4%), a subset biased toward deep-overlap configurations; P5's miss is partly "this measure is unusable on this geometry" and partly subset selection, and the two were not separated.
- The convex deficit here is a pixel count (filled-hull pixels), which differs systematically from a contourArea-based deficit; the round is internally consistent, but comparison with convexity indices in the literature (such as solidity) needs a conversion.
- The corridor is a band around the centre segment, so at small rc it contains the bridge disc's own edge crescents as well as the neck concavities proper; no control in this round separates the two, and the small-rc plateau reading in §3.5 inherits that ambiguity.
- All evidence is still from this one simulator: petal geometry sets the global deficit's size and composition. The corridor conclusion should transfer to shapes whose parts are near-convex and whose junctions form necks, but it has not been tested on a second shape family.

## 6. References and sources

1. Earlier papers in this series: Guangyi Zhao, "Merged Area Is Not the Sum of Its Parts" (2026-12-21) — §3.3's reversed fill shape and §5's two unverified mechanisms are this paper's brief; "The Critical Bridge Radius as a Function of Bud Radius" (2026-12-14) — the bridge bench and outcome conventions.
2. Code under test: the Bloom-Counter repository, simulator/generate.py (_foliage_background, _draw_bud) and detector/color_segmentation.py (ColorSegmentationDetector; defaults min_area=120, bloom_area_min=900, morph_kernel=7); hull and defect computations via OpenCV convexHull / convexityDefects.
3. This round's data (archived under the project data/ directory and mirrored with the English text to the tech-deep-dives repository): 2026-12-29-convex-deficit-prereg.md (pre-registration: new measures and P1–P7), 2026-12-29-convex-deficit-bench.py and 2026-12-29-convex-deficit-bench.json (all 504 trials: three-stage deficits, defect geometry, reconciliation accounts), 2026-12-29-convex-deficit-posthoc.py and 2026-12-29-convex-deficit-posthoc.json (grouped medians, Spearman values and the pre-registration scorecard, recomputed from raw values); post-hoc exploration: 2026-12-29-neck-corridor-bench.py, 2026-12-29-neck-corridor-bench.json and 2026-12-29-neck-corridor-posthoc.json (corridor accounting; trial-exact replication against the main bench, zero mismatches).

---

Author: Guangyi Zhao. The experiments, code and data in this article are clean-room work of my own and involve no client information.
