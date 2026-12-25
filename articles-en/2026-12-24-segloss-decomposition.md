# Not Colourless, Just a Few Pixels Left: Decomposing the 68 Segmentation Losses — Widening the HSV Ranges Recovers 40, NEAREST Recovers 37, but Recovery Is Not Rescue

Author: Guangyi Zhao
Date: 2026-12-24

## 1. Problem and background

The three-level attribution in my 2026-12-17 article produced a merged label: at s=0.10, 68 of 76 buds were recorded as "segmentation loss" — the raw mask held no contour containing their centre. That label mixes at least two mechanisms with opposite remedies: INTER_AREA averaging diluting a small bud's colour out of the HSV ranges (colour dilution), versus pixels surviving downscaling but landing just outside the detector's HSV boundaries (boundary effect). The first calls for a different downscale or a different route; the second only for wider thresholds. Without decomposition, all you can do is guess at a total.

This round runs a preregistered 2×2 factorial (data/2026-12-24-segloss-decomp-prereg.md, frozen before the run, predictions P1–P7): downscale method (INTER_AREA / INTER_NEAREST) × HSV ranges (standard / widened), on the same scenes, clutter and scoring as the 2026-12-17 bench, at s=0.10 only; plus a per-bud window diagnostic for the 68 lost buds, and a side test of U-route CUBIC interpolation against LINEAR at this scale.

Three headline results. **First, both mechanisms are real and close in size: NEAREST nets 35 recoveries (segmentation loss 68→33), widening nets 40 (68→28) — widening slightly more. I had bet on dilution dominating; I bet wrong.** The overlap is large: of the 51 buds either single arm recovers, 26 are recovered by both; both together net 49 (68→19), and only 9 buds are lost under all four arms. **Second, the label itself misleads: not one of the 68 buds has an empty window** — inside a radius-2 (5×5) window around each centre, the standard mask hits a median of 3 pixels, and the nearest petal pixel is at most 0.82 px from the centre. What is lost is not colour but contour: the few surviving pixels cannot form a centre-containing contour of area ≥1 (window pixels were not attribution-isolated and may include neighbour petals; see §5 — the window being non-empty is unaffected). **Third, recovery is not rescue: most buds NEAREST recovers at the raw-mask level are then killed by kernel-3 morphology (morphology loss 7→43), and its detection-level bud recall is 0.000; the widened arm keeps 23 alive (bud recall 0.2895) at the price of clutter pass-through rising from 26 to 43.** The CUBIC side result is the cleanest: U-CUBIC reaches bud recall 1.000 at s=0.10, 13 buds above LINEAR's 0.8289 — beyond the preregistered cap I had set.

## 2. Method

Bench identical in source to 2026-12-17: 4 scenes (seeds 101/202/303/404; 210 targets, 134 blooms, 76 buds), 256 planted clutter items, INTER_AREA downscale as baseline. Detector HSV ranges per source (detector/color_segmentation.py, `_petal_mask`): pink (125,50,50)–(170,255,255), white (0,0,170)–(179,70,255), yellow (18,80,80)–(40,255,255).

Four arms (segmentation loss measured at the raw-mask level, then morphology/floor/survival and detection under the P configuration: kernel 3, floor 1, class threshold 9):

- AA: INTER_AREA + standard HSV (baseline; must replicate 68/7/0/1 from 2026-12-17).
- AN: INTER_NEAREST + standard HSV. NEAREST does no averaging and preserves sampled pixels' original colours, switching the dilution mechanism off; its cost is sampling drops.
- WA: INTER_AREA + widened HSV. Widening rule frozen in advance, same for all three ranges: H extended by 8 on both ends (pink 117–178, yellow 10–48; white H already full-range), S lower bound −20 (pink 30, white upper bound raised to 90, yellow 60), V lower bound −20 (pink 30, white 150, yellow 60).
- WN: INTER_NEAREST + widened HSV, both mechanisms off, to measure interaction.

The per-bud diagnostic covers only AA's 68 lost buds: petal-mask hits inside a radius-2 window in the AA small image, distance to the nearest petal pixel, whether the centre pixel itself hits, and a full-resolution check that each centre hits the standard mask at s=1 (all 68 do — they were segmentable at full size). U side arms follow the 2026-12-17 U configuration (upscale back to 1280×960, parameters 120/900/7), LINEAR vs CUBIC only.

One attribution detail matters for §3.3: segmentation loss means "no centre-containing contour of area ≥1" — a single-pixel contour has polygon area 0 and counts as lost.

## 3. Measurements

### 3.1 Baseline replication and the 2×2 table (P1 hit)

AA reproduces 68/7/0/1 exactly (P1 hit; no bench drift). Raw-mask segmentation losses:

| Arm | Downscale | HSV | Seg loss | Net recovered | Morph loss | Survives | Detection bud recall |
|---|---|---|---|---|---|---|---|
| AA | AREA | standard | 68 | — | 7 | 1 | 0.0132 |
| AN | NEAREST | standard | 33 | 35 | 43 | 0 | 0.0000 |
| WA | AREA | widened | 28 | 40 | 25 | 23 | 0.2895 |
| WN | NEAREST | widened | 19 | 49 | 54 | 3 | 0.0395 |

Per-bud set accounting (recomputed from raw values post hoc): of AA's 68, AN alone recovers 11, WA alone 14, both recover 26, either single arm recovers 51. WN also recovers 51 gross, but overlaps the single-arm union in only 43: it recovers 8 more that neither single arm gets, loses back 8 the singles get, and adds 2 new losses among buds AA did not lose — hence WN seg loss = 68 − 51 + 2 = 19, and buds lost under all four arms = 68 − 51 − 8 = 9. Gross vs net: AN recovers 37 gross with 2 new losses (net 35); WA recovers 40 gross with 0 new losses. "Net recovered" in the table is always relative to AA's 68. Tolerance note (same convention as 2026-12-17): WA attribution survival is 23 vs 22 buds detected (recall 0.2895), U-LINEAR 64 vs 63 — one bud each falls between the centre-containing attribution criterion and the centre-distance detection matching; it is not attribution loss.

### 3.2 Prediction scorecard: the dilution-first bet was wrong (P2 hit, P3 missed, P4 hit)

P2 (NEAREST recovers at least half) hit: net 35 ≥ 34. P3 (boundary secondary: WA recovers less than AN, at least 5) missed: WA nets 40, more than AN's 35 — the boundary effect is not only real, it is slightly larger. My prior came from an intuition that at s=0.10 averaging must be the main killer. The data says AREA-averaged values mostly land near the range edges, where one widening step fishes them back, while NEAREST buys original colours at the price of 2 sampling losses and jagged fragments. P4 (non-negative interaction, by its preregistered criterion WN ≤ min(single arms)) hit: 19 ≤ 28; in additivity terms the singles' net recoveries sum to 75 against a joint net of 49 (sub-additive, overlap 26) — both mechanisms act on the same buds, and their gains do not add.

### 3.3 Window diagnostic: what is lost is the contour, not the colour (P5 missed, direction reversed)

P5 bet that ≥50% of the 68 would show zero standard-mask hits in the radius-2 window. Measured: 0 of 68. Finer diagnostics (post hoc): window hits median 3, min 1, max 6; nearest petal pixel distance median 0.41 px, max 0.82 px; in 48 of 68 the centre pixel itself hits the mask. These buds are not "averaged away" in the small image: their petal pixels sit right next to the centre, only 1–6 of them, forming contours of polygon area 0 (single pixels / thin lines) or not containing the centre — lost under the area-≥1 centre-containing criterion. The form dilution takes on this bench (pending attribution isolation) is not erasing colour but shredding a petal into a few in-range pixels: the colour passes, the area does not. This corrects how this series has pictured seg_loss, and it explains the large overlap in §3.1: sampling changes and range widening both resuscitate the same fragments, up to the point where contour area crosses 1.

### 3.4 Recovery is not rescue: morphology eats NEAREST's recoveries (P6 hit)

Past the raw mask sits morphology. Morphology losses: AA 7, WA 25, AN 43, WN 54 — not monotone in recovery count: WA recovers the most (40) yet loses only 25, AN recovers 37 and loses 43. The split follows the downscale method, not the recovery volume: the two NEAREST arms (43/54) sit far above the two AREA arms (7/25). An unverified explanation: widened ranges let fragment pixels connect into patches that survive opening, while NEAREST's preserved pixels stay isolated specks — exactly what CLOSE+OPEN hunts. AN recovers 37 at mask level, keeps 0 alive, detection bud recall 0.0000, below baseline; WN keeps 3, recall 0.0395. Only WA turns recovery into recall: 23 survive, recall 0.2895, at the stated price — clean precision 0.9209 (AA 0.9690), clutter pass-through 43 vs 26, FP 53 vs 30 (P6 hit: widening costs more than NEAREST, and WA clean precision is below AA). Conversely AN/WN clutter pass-through drops to 18 (FP 21/22): NEAREST fragmentation is equally lethal to clutter, and morphology clears both — not a virtue, the same indiscriminate kill.

### 3.5 U side arm: CUBIC recovers every bud at s=0.10 (P7 half hit)

U-LINEAR replicates 2026-12-17: bud recall 0.8289, attribution 0/0/12/64. U-CUBIC: bud recall 1.000 (76/76), attribution 0/0/0/76, pooled F1 0.9905 vs LINEAR's 0.9610; on cluttered images CUBIC passes 125 clutter items vs LINEAR's 98, FP 128 vs 101. P7 bet "CUBIC ≥ LINEAR and the gap ≤10 buds": direction hit, magnitude missed — the actual gap is 13 buds (0.1711), past the preregistered cap by 3. On the recall side CUBIC pushes all 12 of LINEAR's floor-level buds over the line; whether that is net-positive depends on the scene's FP tolerance, with the cost listed in the same breath. The 2026-10-24 qualitative "CUBIC holds up best" now has its quantitative version at this scale.

## 4. Analysis and trade-offs

First, "segmentation loss" needs renaming or splitting. None of the 68 is truly pixel-less: the category in fact holds fragmentation loss — colour in range, contour area below threshold. Earlier articles in this series (including my own 2026-12-17 wording) told seg_loss as a colour story; on this evidence it should be read as an area/fragmentation story, and future citations of the three-level attribution should use that reading.

Second, the prescription ledger is now complete for three routes: widened HSV is the largest recall gain among the four arms (+0.2763; WN also gains a small +0.0263) but charges clutter +17 and clean precision −4.8 points, and its widening values are one specific set, untested on other scenes; NEAREST alone is net-negative (busy at mask level, zero at detection level) and only in combination pushes segmentation loss 9 lower, still eaten by morphology; the only arm that maxes this scale is U-CUBIC (recall 1.000, clean F1 0.9905), priced in compute as before plus FP 128 on cluttered images. The 2026-12-17 conclusion that the deep-scale answer lives at route level is consistent with this round at s=0.10, and CUBIC adds same-scale evidence; other scales were not retested and are not extrapolated.

Third, a methodological note: both magnitude predictions (P3, P5) failed the same way — imagining "averaged pixel" as "colour gone". One cheap diagnostic (how many in-range pixels remain in the window?) would have prevented it; it was only run post hoc here. From the next round on, any decomposition of a merged label starts with per-case diagnostics before predictions are written.

## 5. Limitations and open questions

- Only s=0.10 was decomposed: seg_loss is 13/40 at s=0.15/0.12 (per the 2026-12-17 bench's P-arm attribution), and whether the fragment composition is of the same type there is unmeasured; composition drift across s is a separate pool item.
- The widening rule is a single setting: recovery is a function of widening width, and no width sweep (recovery–cost curve) was run; WA's 40 is not "the total" of the boundary effect.
- Window-diagnostic hit pixels may include neighbour petals: nearest-pixel distance ≤0.82 px puts them beside the centre, but per-bud attribution isolation (redrawing each bud alone) was not done; "the fragments are the bud's own" is a strong inference, not per-case proof.
- NEAREST's 2 new losses are counted, not localised: sampling skip vs jagged recolouring is unresolved per case.
- All evidence is still this simulator: fragment shapes and the contour-area criterion are this pipeline's numbers (OpenCV contourArea, kernel 3, these colour ranges). What transfers is the method — split merged labels — and the order: diagnose first, predict second.

## 6. References

1. Prior work: Guangyi Zhao, "Kernel 1 Stops at 0.61, Changing Route Returns to 1.00" (2026-12-17) — source of the 68 segmentation losses and the three-level attribution, and of the untested CUBIC item; "The Feasible Band Does Not Narrow Gradually" (2026-12-04) — the earlier isolation convention; "Upscaling Back to Calibration Size Wins" (2026-10-24) — the qualitative CUBIC prior.
2. Code under test: Bloom-Counter repository, detector/color_segmentation.py (the `_petal_mask` HSV ranges and detect()'s morphology and contourArea conventions), simulator/generate.py (scene generation).
3. This round's data (archived under data/ in the project, mirrored to the tech-deep-dives repository): 2026-12-24-segloss-decomp-prereg.md (preregistration, widening rule and P1–P7), 2026-12-24-segloss-decomp-bench.py, 2026-12-24-segloss-decomp-bench.json (four-arm attribution/detection and per-bud window diagnostics), 2026-12-24-segloss-decomp-posthoc.py and 2026-12-24-segloss-decomp-posthoc.json (per-bud set accounting and fine diagnostics recomputed from raw values).

---

Author: Guangyi Zhao. The experiment design, code and data in this article are clean-room work of my own: the scene generator, detector and analysis scripts are my own project and hand-written code, experiments ran only on my machine, and no client information or third-party system is involved.
