# Two Stray Fragments Revive s=0.17; Three Buds Buy Exactly One Cell: A Two-Sided Sensitivity Table for a Feasibility Band

Author: Guangyi Zhao
Date: 2026-12-25

## 1. Problem and background

The 2026-12-18 installment pinned the closure point of the feasibility band at (0.17, 0.18] and left two explicit debts. First, the leak tolerance had only been tested up to ≤1 per caliber: the s=0.17 plateau cells leak 1/2, short by exactly one extra fragment in the radius caliber — what shape would its band take at tolerance 2, and how does the whole table move along the tolerance ladder 0/1/2? Second, sensitivity had been run on only one leg of rule D: the other leg is the recall clause (clean-image bud recall no lower than the same-tier baseline). What happens if that becomes "no lower than baseline minus δ buds", and which of the two clauses is actually the rigid one? Nobody had computed it.

This installment settles both legs and widens the scope from the deep tiers to the full table: 13 scale tiers (s from 1.0 down to 0.10) × 10 margin steps m, 130 cells in all, leak tolerance t ∈ {0, 1, 2} (computed both per-caliber and as a combined sum) crossed with recall tolerance δ ∈ {0, 1, 2, 3} buds — all recomputed cell by cell from the three archived bench datasets, with no new bench run. The three datasets were first cross-checked on their overlapping tiers: 30 overlapping cells, four quantities each, all identical — no drift anywhere the sources overlap.

The headline: the two clauses differ in rigidity by an order of magnitude. Of the 130 cells, 86 are blocked by the leak clause alone, 6 by the recall clause alone, and exactly 1 by both. The ladder elasticity is just as asymmetric. Raising the leak tolerance (per-caliber) rescues 19 cells at the first step and 11 more at the second; the second step gives the s=0.17 tier a band (its 7 plateau cells, band [-0.25, +0.25], matching the pre-registration word for word; the tier's other 3 cells stay out, see §3.2). Raising the recall tolerance from δ=0 to δ=3 rescues exactly one cell in the whole table — s=0.3, m=+0.40, whose recall deficit is exactly 3 buds, sitting on the outermost edge of the tolerance band. Every other recall-only cell is short by 9, 9, 16, 24, or 24 buds, and the single doubly-blocked cell by 22: on this bench, recall is a staircase, not a slope, and a 3-bud tolerance band is a neighborhood almost nobody lives in.

The wording dispute also gets its full-table account: "tolerance ≤ t" read per-caliber versus as a combined sum disagrees on 2 tiers at t=1 and on 3 tiers at t=2 — the wider the tolerance, the more the two readings diverge.

The design was frozen to disk before recomputation (data/2026-12-25-tolerance-ladder-prereg.md), with six pre-registered predictions scored at the end: three full hits, two partial, one miss.

## 2. Method

Three archived bench files supply the per-cell quantities (clean-image bud recall, true-subfloor leaks, radius-label leaks, effective floor): 2026-11-19 (s ∈ {1.0, 0.8, 0.65, 0.5, 0.4, 0.3, 0.22}), 2026-12-04 (s ∈ {0.22, 0.18, 0.15, 0.12, 0.10}), and 2026-12-18 (s ∈ {0.18, 0.17, 0.16, 0.15}). Scenes, clutter planting, the P/A3 detection route, and scoring are verbatim-identical across the three (4 scenes, 210 targets, 76 buds, 256 clutter items); see the three earlier installments for details.

Two bookkeeping disclosures up front. First, the bench files store bud recall rounded to four decimals; this run reconstructs the integer count as k/76 (there are 76 buds, so recall must be k/76) before comparing. This is not pedantry: one cell (s=0.3, m=+0.40) has stored recall 0.9605 against a δ=3 line of 1 − 3/76 = 0.960526… — a gap of 0.00003. On the rounded value it fails; on the integer count it sits exactly on the line and passes. The conclusion flips (see §3.3). Second, rule D keeps its frozen intent reading: feasible = recall ≥ the same-tier m=0 baseline, and zero leaks in both calibers. Tiers s ≤ 0.16 are baseline-collapsed (baseline recall < 0.5); their bands are formal only and are flagged as such. Band widths are endpoint differences on the m grid.

Sensitivity definitions (fixed before recomputation, report-only; rule D itself is unchanged): leak ladder t ∈ {0, 1, 2}, per-caliber form = each caliber ≤ t, combined form = sum of both calibers ≤ t, recall clause untouched; recall ladder δ ∈ {0, 1, 2, 3}, feasible line = baseline − δ/76, leak clause kept at zero tolerance. The rigidity account uses the three pre-registered measures: cells blocked by one clause alone, cells rescued per ladder step, and band existence in the deep-tier (s ≤ 0.22) cross table.

## 3. Measurements

### 3.1 The rigidity ledger: 86 to 6 to 1

Classifying all 130 cells under rule D's two clauses: 37 feasible; 86 pass recall and are blocked by leaks alone; 6 have zero leaks and are blocked by recall alone; 1 is blocked by both (s=0.17, m=+0.40: leaks 1/1, recall deficit 22 buds).

The six recall-only cells, listed in full: s=0.3, m=+0.40 (deficit 3); s=0.22, m=+0.15 and +0.25 (deficit 9 each), m=+0.40 (deficit 16); s=0.18, m=+0.25 and +0.40 (deficit 24 each). This list *is* the shape of the recall clause's rigidity: past the boundary case of 3, deficits start at 9 — there is no cell short by 1, 2, 4, or 5 buds. As m grows, recall moves in plateaus and cliffs (one floor step drops a whole cohort of buds across the line at once), not continuously.

### 3.2 The leak ladder (per-caliber): +19 cells, then +11, and s=0.17 comes back whole

| s | t=0 (rule D) | t=1 | t=2 |
|---|---|---|---|
| 1.0 | [-0.07, +0.40] | same | same |
| 0.8 | [+0.07, +0.40] | [-0.07, +0.40] | same |
| 0.65 | [0.00, +0.40] | same | same |
| 0.5 | [+0.07, +0.40] | same | same |
| 0.4 | [+0.07, +0.40] | [0.00, +0.40] | same |
| 0.3 | [0.00, +0.25] | [-0.25, +0.25] | same |
| 0.22 | [-0.15, +0.07] | same | [-0.40, +0.07] |
| 0.18 | [-0.25, +0.15] | same | [-0.60, +0.15] |
| 0.17 | none | none | [-0.25, +0.25] |
| 0.16 | none | [-0.15, +0.40] | same |
| 0.15 | none | [-0.07, +0.40] | same |
| 0.12 | none | none | none |
| 0.10 | none | none | none |

The 19 cells rescued at t=0→1 come in two kinds: deep-tier whole plateaus (7 cells at 0.16 and 6 at 0.15, all leaking 1/1 with recall exactly at baseline, verified cell by cell in the earlier installment) and shallow radius-only single-leak cells (3 at 0.3, 1 at 0.4, 2 at 0.8 — true-caliber leaks 0, radius-caliber leaks 1, recall perfect). The shallow batch is new information: earlier work only audited the deep tiers and never saw that a set of shallow cells was also one radius fragment away from feasible. The 11 cells rescued at t=1→2 are all of one shape, leaks 1/2 (true 1, radius 2): the 0.17 plateau, 7 cells, giving that tier a band (its m=-0.60/-0.40 cells, leaking 3/4, and the doubly-blocked m=+0.40 cell stay out); plus 2 negative-side cells at 0.18 (band's lower edge extends from -0.25 to -0.60) and 2 at 0.22 (from -0.15 to -0.40). In other words, the entire bench contains exactly 11 cells that are "two fragments away", all on the negative side or the 0.17 plateau. Extrapolating this table's shapes, a step to t=3 would reach only the 3/4 and 3/5 deep negative cells and the collapsed 0.12/0.10 tiers; that is an extrapolation, not a measurement — per the pre-registration, it was not computed.

The combined-sum ladder wears a different face: t=0→1 rescues only 6 cells (the radius single-leak cells whose sum is exactly 1; the 0.16/0.15 plateaus sum to 2 and stay out, consistent with the earlier D″ result), and t=1→2 rescues 13 (the 0.16/0.15 plateaus, sum exactly 2, arriving a full step late). At t=2 the combined form's feasible set still trails the per-caliber form by exactly those 11 cells of shape 1/2.

### 3.3 The recall ladder: δ up to 3 moves exactly one cell

At δ=1 and δ=2 every band in the table is identical to rule D; rescued cells: zero. At δ=3 exactly one cell moves: s=0.3, m=+0.40, recall 73/76 against a baseline of 76/76 — a deficit of exactly 3 buds, on the line — and that tier's band extends from +0.25 to +0.40 at the top. The remaining five recall-only cells are short by 9, 9, 16, 24, 24; reaching the next one takes δ=9, which is no longer a tolerance band but a 12% rewrite of the recall clause itself.

In the deep-tier cross table (s ≤ 0.22, all 12 combinations of per-caliber t × δ), δ's effect is a clean zero: every deep band depends only on t, and moving δ from 0 to 3 changes no deep band's existence or edges. The one cell δ does rescue sits at shallow s=0.3, outside the cross table's scope — stated explicitly here so "δ does nothing in the cross table" is not misread as "δ does nothing anywhere".

### 3.4 Per-caliber vs combined: the wider the tolerance, the wider the disagreement

The two readings disagree on 2 tiers at t=1 (0.16 and 0.15: band under per-caliber, none under combined) and on 3 tiers at t=2 (0.17: band versus none; 0.18 and 0.22: both have bands, but the lower edges differ, -0.60 vs -0.25 and -0.40 vs -0.15). The source is the same batch of 1/2-shaped cells: the per-caliber reading asks "is the worst caliber ≤ 2?" and waves them through; the combined reading asks "is 1 + 2 = 3 ≤ 2?" and stops them. At tolerance 2, the two wordings differ by the life or death of an entire s tier plus two band edges — "a tolerance of two" is not a complete sentence until the reading is named.

### 3.5 Pre-registration scorecard

P1 (t=2 revives 0.17): full hit — the band is exactly [-0.25, +0.25] (plateau floors 3/4, leaks 1/2, recall at baseline), and the floor-5 cell (leaks 1/1) stays out on its 22-bud recall deficit. P2 (combined-form divergence): partial — 0.17 indeed has no band at combined ≤2, and 0.16/0.15 indeed agree across readings at t=2; but the divergence count was predicted to shrink from 2 tiers to 1 and instead grew to 3, because the same 1/2-shaped cells also sit on the negative side of 0.18/0.22 (sum 3), prying the two readings apart on band edges there too. I watched the 0.17 plateau and missed its siblings. P3 (shallow tiers unchanged): miss — 1.0/0.65/0.5 are indeed untouched throughout, but 0.8/0.4/0.3 change their lower edges already at t=1 on radius single-leak cells; my prediction looked only at the feasible cells themselves and not at the infeasible neighbors sitting one radius fragment away. P4 (recall ladder nearly useless): full hit, and more extreme than registered — exactly 1 cell rescued (≤3 predicted), no new tier gains a band (the cell only extends an existing band's edge). P5 (rigidity asymmetry): full hit — blocked-alone 86 vs 6 (14.3×, ≥3× predicted); leak ladder steps gain 19 and 11 (two digits), the recall ladder's three steps gain 1 in total (one digit). P6 (cross table): full hit — δ changes no deep band; at per-caliber t=2 exactly 5 deep tiers have bands (0.22/0.18/0.17/0.16/0.15); 0.12/0.10 have none under any cross combination.

## 4. Analysis and trade-offs

First, rule D's two clauses are not the same kind of hard. The leak clause guards discrete fragment events: leak counts are small integers — 0, 1, 2, 3, 5 — and each unit of tolerance lets a whole cohort of cells sitting on that line through at once. It is a gate with detents. The recall clause guards plateau cliffs: the deficit is either 0 (on the plateau, equal to baseline) or 9 buds and up (one floor step drops a whole cohort), and a 3-bud tolerance band lands in empty territory. Running the same "loosen it by one and see" sensitivity analysis on both and getting elasticities an order of magnitude apart is not evidence the rule was written lopsidedly; it is two different distributions doing what they do. The practical consequence, scoped to the ranges actually tested (δ ≤ 3, t ≤ 2): if rule D's strictness is ever up for debate, only the leak clause is debatable. The recall clause has no slack to discuss within δ ≤ 3; changing it means redefining the baseline itself (say, 90% of baseline), which is a different rule, not a sensitivity.

Second, the shape of a sensitivity ladder is itself information. The per-caliber leak gains decay (19, then 11 — the on-the-line cohorts thin out), while the combined-form gains grow (6, then 13 — the sum-exactly-2 plateaus arrive late in one batch). The two curves have not converged by t=2 (feasible sets still differ by 11 cells). Quoting a tolerance sensitivity at a single t under a single reading is sampling one point from four curves; the full-table format used here (t ∈ {0, 1, 2} × both readings, reported together) should be the floor for citing sensitivity numbers in this series from now on.

Third, integer counts versus rounded ratios is not a bookkeeping nicety — it sits exactly on a conclusion boundary. The only cell the recall tolerance rescues passes or fails depending on whether recall is compared as k/76 or as a four-decimal stored value, a difference of 0.00003. Any pipeline that stores ratios as fixed decimals and later compares them against thresholds has cells like this buried at every threshold edge. Reconstruct the count first, then compare: that belongs on the data-hygiene checklist for detection pipelines.

Fourth, the s=0.17 verdict gets its completion. The 2026-12-18 installment called it "a door that died on its own, closed under all three readings"; the completed statement is "closed under every reading at tolerance ≤1, and revived whole at tolerance 2 (per-caliber)" — it was exactly two fragments from feasible, one step deeper than the 0.15/0.16 doors (one fragment). The deep tiers now sort into a clean ladder of fragment distances: 0.15/0.16 at distance 1, 0.17 at distance 2, 0.12/0.10 beyond 3 *and* with collapsed recall plateaus, where distance stops being the right unit. The closure taxonomy (rule-relative vs reading-independent) can accordingly be rewritten as fragment distance: distance 1 or 2 closures are rule-pricing questions; closures at larger distance, or accompanied by recall collapse, are pipeline questions.

## 5. Limitations and open problems

- This installment is an archival recomputation, not a new experiment: every number inherits the benches' rig and seeds (4 scenes, 76 buds, 256 clutter items). Leak counts remain small-sample discrete counts, and a single fragment crossing the line carries downsampling-phase luck; with a different seed set, the distribution of 1/2-shaped cells will move, and the per-tier fragment distances must not be extrapolated. What transfers is the ladder-reading method and the two-clause rigidity comparison.
- The ladders stop where the pre-registration capped them (t ≤ 2, δ ≤ 3). The t=3 shape is predicted qualitatively in §3.2 but not tabulated. For δ ∈ [4, 8] the recall-only list (deficits 3/9/9/16/24/24, plus the doubly-blocked cell at 22) implies zero rescues, but the cross-increment when δ and t are loosened together was not computed for that range, and is marked uncomputed rather than asserted.
- The recall tolerance is denominated in buds (an absolute count), so its relative width shrinks as scenes carry more buds: δ=3 is 3.9% of this bench's 76. A proportional variant (e.g., 5% of baseline) was not run as a control, and the equivalence point between the two denominations is unmeasured.
- Beyond per-caliber and combined there is a third wording — constrain only the true caliber and merely report the radius caliber — which was not computed. All radius-caliber leaks trace to the known r=6 square edge-rounding artifact (see 2026-10-30); if that artifact is fixed on the simulator side, the radius column may zero out entirely and the two readings' divergence with it. That is a rig-repair question, not a rule question, and is left for a simulator-revision round.
- All numbers remain this simulator's and this pipeline's (INTER_AREA, kernel floor 3, color ranges): fragment distances and the 86-to-6 rigidity ratio do not transfer directly to real photographs. What transfers is method — run sensitivity on the two clauses separately, name the tolerance reading (per-caliber or combined) whenever a tolerance is quoted, and reconstruct integer counts before comparing ratios against thresholds.

## 6. References

- Earlier installments in this repository: "One Fragment Short, the Band Is Gone" (2026-12-18; the closure point, the D′/D″ sensitivity, and the source of both questions here), "The Band Does Not Narrow: It Widens, Then Vanishes Whole" (2026-12-04; deep-tier cell data), "A 40% Higher Floor Costs Three Buds in Ten at s=0.22" (2026-11-19; shallow-tier cell data and rule D's frozen text), "Zoom In Three Times and the Floor Leaks a Whole Layer" (2026-10-30; the radius caliber and the r=6 square rounding artifact) — same scenes, seeds, and planting protocol throughout.
- This installment's pre-registration, recomputation script, and results: data/2026-12-25-tolerance-ladder-prereg.md (frozen before recomputation; definitions and six predictions), data/2026-12-25-tolerance-ladder-posthoc.py, data/2026-12-25-tolerance-ladder-posthoc.json (all 130 cells, both ladders in full, the cross table, the rigidity ledger, and the 30-cell overlap check); source cell data in data/2026-11-19-downscale-margin-bench.json, data/2026-12-04-deepdown-band-bench.json, data/2026-12-18-closure-point-bench.json.
- Bloom-Counter repository (MIT; detector and simulator): https://github.com/Ezra-Zhao/Bloom-Counter — detector at detector/color_segmentation.py; simulator at simulator/generate.py (bud radii sampled 11–17, blooms 30–50).
- OpenCV documentation: resize and INTER_AREA, morphologyEx, findContours and contourArea: https://docs.opencv.org/4.x/ .

---

Author: Guangyi Zhao. All code and experiments described here are the author's own clean-room work: the detector, simulator, clutter planting, and measurement scripts were written by the author, and the experiments were run on locally synthesized data. No client data, client images, or identifiable information is involved.
