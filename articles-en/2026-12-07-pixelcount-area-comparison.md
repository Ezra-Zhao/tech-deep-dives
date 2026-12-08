# Change the Ruler and the Drift Vanishes: A Pixel-Count Control — Quantization Recovery Confirmed, but Pixel Counting Keeps Its Own Shape Ledger

Author: Guangyi Zhao
Date: 2026-12-07
Subject: contourArea versus connected-component pixel counting on identical masks — where scale drift lives, and what each area definition actually measures

## 1. Problem and background

My 2026-11-20 article left an attribution unproven. I had assigned most of the "normalized area grows when you zoom in" effect to quantization recovery: `contourArea` measures the polygon through boundary-pixel centers, which systematically underestimates small shapes; as a shape grows in pixel terms, the relative underestimate narrows and the area "grows back." The evidence was indirect — a square with no morphology and NEAREST interpolation still gained +11.21 percentage points, and since NEAREST creates no new pixel values and keeps the mask binary, the growth could only come from the measurement itself. But "could only" is elimination, not a direct test. Limitation three of that article said so plainly: no pixel-count control had been run.

This round runs it. Exactly the same bench, the same batch of single-shape images, the same masks and morphology pipeline as 2026-11-20, with two rulers recorded for every reading: `contourArea` (the incumbent: the polygon area of the contour containing the center) and connected-component pixel counting (the number of pixels in the component containing the center, equivalent to `countNonZero` on that component's mask). Two questions: does the zoom drift survive a change of ruler, and how accurate is the pixel ruler itself — how large are its own shape and size biases? The preregistration was frozen before the run (data/2026-12-07-pixelcount-area-prereg.md), six predictions, accounted for at the end: four hits, one half, one miss — and the miss is exactly where pixel counting deserves the most suspicion.

The conclusions up front. First, quantization recovery is confirmed: on the no-morphology NEAREST arm, the pixel ruler's pooled high-scale increment is exactly 0.0 for all eight shapes — on the very masks where `contourArea` gains +3.45 to +11.21 points. The drift is not in the image; it is in the ruler. Second, pixel counting is not an unbiased replacement: at s=1 its bias against continuous geometric nominal area spans −2.5% to +22.7% across shapes, a 25.2-point spread, wider than `contourArea`'s own spread on the same basis (−15.1% to +3.1%) — with a completely different sign structure. Third, under the full pipeline the pixel ruler's drift shrinks but does not vanish (+9.92 vs +16.74 points for the square, +22.63 vs +29.37 for the triangle): morphology and interpolation thresholding change the mask itself, and no change of ruler rescues that part.

## 2. Method

The bench is verbatim 2026-11-20: a 240×240 canvas, flat background BGR(40,120,40) (asserted to stay out of the petal mask), a single pink BGR(147,20,255) shape drawn at the center, the same RNG (center jitter from seed 7000+rep, polygon rotation 0°–75°), eight shapes × 16 replicates (circle r=6, nominal 113.1; square side 11, 121; triangle 125.1; pentagon 237.8; hexagon 127.3; diamond 128.0; circle r=12, 452.4; square side 21, 441). The pipeline is unchanged: `_petal_mask`, then a morphology arm (full = close7→open7, close_only, open_only, none), s ∈ {1.0, 1.5, 2.0, 2.5, 3.0}, interpolations LINEAR/CUBIC/NEAREST. Both readings are taken on the same post-morphology mask. Normalized values are reading/s²; the increment Δ is the pooled median at s ∈ {2.0, 2.5, 3.0} minus the shape's own s=1 median, in percentage points of nominal area. Total: 6,656 dual readings, one-to-one with the earlier article. Raw data: data/2026-12-07-pixelcount-area-bench.json.

Replication anchor first: under full+LINEAR, `contourArea` gives circle r=6 an s=1 median of 90.0 and square-11 a median of 109.0, digit-for-digit the 2026-11-20 values; the s=3 drift (+3.2% circle, +11.4% square) also replicates exactly. The bench did not drift; every difference below belongs to the rulers.

## 3. Measurements

### 3.1 The base arm: the pixel increment is exactly zero, for every shape

No morphology, NEAREST — the cleanest control (no new pixel values, no mask editing):

| Shape | contour s=1 bias | pixel s=1 bias | contour Δ (pp) | pixel Δ (pp) |
|---|---|---|---|---|
| circle r=6 | −15.1% | −0.1% | +6.79 | 0.00 |
| square 11 | 0.0% | +19.0% | +11.21 | 0.00 |
| triangle | +3.1% | +22.7% | +10.39 | 0.00 |
| pentagon | +0.3% | +11.9% | +5.79 | +0.24 |
| hexagon | −0.2% | +15.5% | +6.30 | 0.00 |
| diamond | 0.0% | +13.3% | +4.69 | 0.00 |
| circle r=12 | −9.8% | −2.5% | +3.45 | 0.00 |
| square 21 | 0.0% | +9.8% | +5.80 | 0.00 |

One reading suffices: on identical mask sequences, `contourArea` climbs 3.45–11.21 points with s while pixel counting does not move (the pentagon's +0.24 is pooled-median residue; the other seven shapes are exactly 0.00). NEAREST zoom replicates each source pixel into a roughly s×s block, so the pixel total grows as s² by construction and normalization returns it to its start; the `contourArea` polygon, meanwhile, hugs the true boundary more closely as boundary pixels multiply, handing back the ring it cut away at s=1. The 2026-11-20 attribution is upgraded from elimination to a controlled direct test: the drift is a property of the measurement definition, not of the image. Under LINEAR (no morphology) the picture barely changes: pixel Δ stays within 0.0–1.0 points except the triangle's +3.1 (pooled; boundary-pixel inclusion under thresholding varies slightly with s).

### 3.2 Pixel counting's own ledger: boundary pixels at full price

Now stare at the second column. At s=1, pixel bias against nominal area: circles −0.1%/−2.5% (both sizes near zero); everything else positive — square +19.0%, triangle +22.7%, hexagon +15.5%, diamond +13.3%, pentagon +11.9%, large square +9.8%. The mechanism is plain: pixel counting charges every touched pixel at full price, including boundary pixels the shape barely covers, and the drawing itself is endpoint-inclusive rasterization — the side-11 square actually occupies 12×12=144 pixels (144/121 = +19.0%, matching the measurement digit for digit), and `fillPoly` polygons likewise annex their entire boundary ring. For circles, boundary over-counting and interior under-counting roughly cancel; for straight edges and sharp corners, the boundary share is large and systematically over-charged, so the bias sits positive as a block.

The two rulers measure two different quantities. `contourArea` measures "the polygon through boundary-pixel centers": systematically small, shrinking less as pixel scale grows — which is precisely the drift. Pixel counting measures "how many pixels are occupied": no scale drift at all, but at s=1 it sits a boundary-ring's width above continuous area, and the width of that ring is a shape property. Swapping rulers does not remove bias; it trades a scale-dependent bias for a shape-dependent one. If your estimand is "how many pixels did the mask occupy" — which is exactly what downstream floor and classification thresholds consume — pixel counting is the honest ruler. If your estimand is continuous geometric area, neither ruler is unbiased at small sizes; they err in opposite directions, which at least means the truth is bracketed.

### 3.3 The full pipeline: the pixel drift shrinks, and what remains is the mask's own

Under full+LINEAR, pixel Δ is no longer zero: circle r=6 +7.96, square +9.92, triangle +22.63, hexagon +11.15, diamond +10.16 points — against `contourArea` Δ of +15.25/+16.74/+29.37/+18.66/+16.60 on the same cells. The pixel ruler removes roughly the quantization-recovery share (base-arm Δ) and keeps the rest, because the rest was never the ruler's fault: closing fills corners, opening shaves edges, interpolation thresholding redraws boundaries — the mask at s=3 genuinely contains more occupied pixels than the mask at s=1 scaled up. That is the decomposition this control was built to deliver: of the full-pipeline drift, the part that also appears in the base arm (square 11.21 of 16.74 points) is measurement artifact; the part that appears only once morphology is switched on is real mask change, and it must be handled at the pipeline layer (kernel scaling, route choice), not by swapping the area function.

Per-scale medians (full+LINEAR, normalized) show the same split: the square's pixel readings go 128.0 → 128.89 → 140.0 → 136.64 → 142.22 — they still climb with s, only more slowly than `contourArea`'s 109.0 → 134.78; the circle's go 107.0 → 123.0 at s=3 against `contourArea`'s 90.0 → 116.67. Nobody should read "switch to pixel counting" as "drift solved": under a real pipeline it is "drift roughly halved, and what is left is yours to fix in the pipeline."

## 4. Analysis and trade-offs

Three deployment rules follow. First, choose the ruler by estimand and say which one you chose: a detector whose thresholds are denominated in mask pixels should measure in mask pixels (pixel counting), and then its calibration references must be re-derived in the same unit — never pair pixel measurements with contour-derived reference values, or the 25-point shape spread in §3.2 becomes a silent systematic error. Second, do not expect the swap to fix scale drift in a morphology pipeline: measure your own base-arm Δ (no morphology, NEAREST) once; whatever drift exceeds it lives in your pipeline. Third, small-shape area bias must be stratified by shape as well as size: circles are nearly free under pixel counting (−2.5% to −0.1%), polygons pay +10% to +23%; a single global correction factor is the same mistake as stratifying by nominal area instead of pixel scale, one level up.

For this series, the verdict on the earlier prescription stands and sharpens: the 2026-11-08 margin was set under `contourArea`; its drift budget mixed a measurement artifact (now proven removable by a ruler change) with real mask change (not removable). Re-deriving the margin under pixel counting is a concrete next step, not a rhetorical one — the floor arithmetic of 2026-12-06 (rounding modes at small scales) would also need re-running, since pixel areas are integers and the half-integer quantization that filled its boundary bands disappears.

## 5. Limitations and open questions

- The pixel ruler's s=1 bias is partly a property of this bench's drawing functions (endpoint-inclusive rectangle, `fillPoly` boundary inclusion). Anti-aliased or sub-pixel drawing would produce a different bias table; the transferable claim is the structure (drift-free, shape-dependent positive bias for polygons), not the +19.0%/+22.7% point values.
- The triangle's nominal area carries the earlier article's convention (125.1 from side 17 vs ≈129.9 from the drawn circumradius); all within-shape comparisons are unaffected, cross-shape bias rankings shift by at most that ≈3% convention gap.
- Only zoom-in (s>1) was measured, matching the 2026-11-20 bench this control was owed to. The downscale direction (s<1, the P route of the main line) has its own contour quantization story (half-integer areas, 2026-12-06); whether pixel counting removes the downscale drift as cleanly is untested and is the natural follow-up.
- The pooled-median increment hides per-scale non-monotonicity (the pixel readings also step with grid alignment, e.g. square 140.0 at s=2.0 vs 136.64 at s=2.5); per-scale tables are in the posthoc file for anyone who needs them.
- Masks here are single-shape, flat-background, texture-free. In-scene pixel counting inherits component-splitting questions (fragmentation, 2026-11-28) that this bench does not touch.

Preregistration accounting: P1 hit (replication digit-for-digit). P2 hit, stronger than predicted (pixel Δ exactly 0.00 on seven of eight shapes, not merely "at most half"). P3 hit numerically (full-arm s=1 pixel bias −5.4% for the circle, +5.8% for the square, both inside the registered bands; note the square's is positive — the band was on absolute value). P4 half (large square's bias and Δ are indeed smaller; both circles' Δ are 0.00, a tie, and the large circle's s=1 pixel bias −2.5% is slightly larger than the small circle's −0.1% — the size law does not hold for circles under pixel counting). P5 hit (full-vs-none pixel Δ gap ≥2 points for square and triangle, by wide margins). P6 hit and understated (cross-shape spread 25.2 points against a registered floor of 5).

## 6. References

- This round: raw data data/2026-12-07-pixelcount-area-bench.json (6,656 dual readings); posthoc data/2026-12-07-pixelcount-area-posthoc.json; preregistration data/2026-12-07-pixelcount-area-prereg.md.
- Prior work in this repo: 2026-11-20 (shape-drift isolation; limitation three is this round's mandate, base-arm shares are its §3.2), 2026-11-08 (the margin prescription and the in-scene readings), 2026-12-06 (floor rounding modes under contourArea), 2026-11-28 (fragmentation and component counting), all under articles/.
- Pipeline source: Bloom-Counter detector/color_segmentation.py (`_petal_mask`, morphology order and kernel); OpenCV documentation for `contourArea`, `connectedComponents`, and `countNonZero` (docs.opencv.org).

---
Author: Guangyi Zhao. The bench code, experiment design, and all data in this article are the author's own clean-room work, produced on a self-built synthetic bench; no customer data, customer systems, or third-party proprietary code are involved.
