# 3.3 V loop: 2x2 tile floorplan estimate (28 Dec 2026)

ESTIMATE from block areas, not a floorplan: no placement, routing, keep-outs or power distribution. Tile: 2x2 analog with VAPWR, 319.24 x 225.76 um = 72,100 um2 (V33_REUSE.md).

## What changed since V33_REUSE.md
1. The decimator is a hardened 1x1 macro, 161 x 111.52 um = 17,955 um2 (GDS runs #150 to #157, precheck 19 of 19, gl_test 5 of 5). V33_REUSE.md assumed 14,000 to 15,000 um2 for a custom macro.
2. The macro already contains the standard-cell clock generator `clkgen_sc` (outputs p1a, p1ab, p1, p1b, p2, p2b, cc on the uio pins). The 10,450 um2 analog clock generator of the first-order tile is not needed. Instead the seven 1.8 V outputs need 3.3 V level shifters (208 um2 each, `levelshift.gds`).
3. The capacitors are smaller: dsm2-v33c, v33d and v33m support set E (loop caps x0.25) and set C (x0.5), vcm 10 pF.

## Budget (um2; low and high where a size is not known)
| block | E (x0.25) | C (x0.5) | basis |
|---|---|---|---|
| loop capacitors, both sides | 7,118 (9.75 pF) | 14,235 (19.5 pF) | 730 um2/pF (V33_REUSE.md), not laid out |
| vcm capacitor 10 pF | 7,300 | 7,300 | same (29 Dec: 2 pF as MOS capacitor, laid out, 919 um2, `V33_LAYOUT_VCMCAP.md`) |
| 4 OTAs | 4,800 to 8,372 | 4,800 to 8,372 | 2,093 each at OTA_SCALE 0.5 (laid out, DRC and LVS clean); low value is my guess for OTA_SCALE 0.25 (about 1,200), not laid out |
| 4 CMFB stages | 2,000 | 2,000 | about 500 each (V33_REUSE.md estimate; 29 Dec: laid out, 822 each, 3,288 in all) |
| comparator | 2,701 | 2,701 | `comp_compact.gds` |
| vcm replica | 957 | 957 | `vcm_replica.gds` (check that it is 1/4 of the OTA) |
| transmission gates | 1,800 to 2,000 | 1,800 to 2,000 | about 16 x 112 um2, count is a guess |
| 7 level shifters | 1,456 | 1,456 | 208 each |
| CIC3 + clock generator macro | 17,955 | 17,955 | tt_submission LEF |
| **sum** | **46,100 to 49,900** | **53,200 to 57,000** | |
| share of the 72,100 um2 tile | **64 to 69 %** | **74 to 79 %** | |
(The 50 pF vcm of the earlier plan would add about 29,200 um2 more than the 10 pF here; the sum would then be 75,000 to 86,000 um2, which does not fit.)

## Reading
- Set E fits on paper at 64 to 69 % before routing. Analog blocks usually need 25 to 35 % of the area for routing, spacing and keep-outs, so E is possible but tight, and C is unlikely to fit with the macro at 17,955 um2.
- The two big items are the decimator macro (about 25 % of the tile) and the capacitors plus vcm (20 to 30 %). Shrinking the macro to a custom size (about 15,000 to 17,000 um2 at 65 % utilisation, not run) would give back 1,000 to 3,000 um2.
- Using the OTA_SCALE 0.25 layout would save up to 3,500 um2; it needs a new OTA layout and DRC/LVS (the laid-out OTA is the 0.5 one).

## Risks that the simulation does not cover
- **Unit capacitors.** The 1 pF MIM unit is 22.2 x 22.2 um. Set E needs 0.5 pF (Cs2) and 0.875 pF (Cs1), so smaller or fractional units, and the ratios Ci1/Cs1 = 2.86 and Ci2/Cs2 = 2 need a common unit of about 0.125 pF. Sets C and E were simulated with mismatch only as a lumped screen (2 % for E, ss/-40, 3 draws, 1.8 V sigmas).
- **Parasitics.** All the capacitor simulations are unextracted. Routing and bottom-plate parasitic of the order of 10 to 50 fF is 2 to 10 % of a 0.5 pF capacitor.
- **Clock phases.** The phases come from a 1.8 V generator through level shifters; skew and non-overlap between the six phases at 3.3 V are not simulated (the loop runs used ideal phases as far as I can see from the workflow; the 1.8 V generator's delay cells set the non-overlap time).
- **Supplies and pins.** Two rails (VAPWR 3.3 V, VDPWR 1.8 V), analog pins ua[0..5], the `uses_vapwr` template flag, and the rail tolerance (loop needs about 2.7 V or more) are unchecked against the shuttle.
- Routing is met3/met4 only in the earlier tile (`top_route.py`); this loop has about 4 times the blocks to wire.

## Decision
Take set E for the floorplan, with a fallback to C only if the macro shrinks or the OTA layout is re-done smaller. Before starting layout: (1) settle the unit capacitor and an extracted-parasitic check of set E, (2) the shuttle rail, (3) dsm2-v33e for the tt corners, (4) a tile-level plan: macro in one corner by its pins, analog core beside it.

## Update, 29 December
The layout4 floorplan (separate document, `layout/floorplan/README_floorplan_v1.md`) replaces the estimates by drawn block sizes. Two items changed since the table above: the CMFB half cell is laid out and was then made more compact (28.66 x 28.685 um = 822 um2, four halves 3,288 um2, `V33_LAYOUT_CMFB_v3.md`; the earlier versions were 1,710 and 1,192 um2), and the vcm capacitor is taken as 2 pF (dsm2-v33v/w: output 85.5 to 87.8 dB for none, 1, 2, 5 pF; `V33_VCM_CAP.md`), drawn as a MOS capacitor of 919 um2 instead of 7,300 (10 pF MIM). With both: set E 41,000 to 44,800 um2 (57 to 62 % of the tile), set C 48,100 to 51,900 um2 (67 to 72 %); with the drawn block sizes of layout4 about 48,000 um2 = 66.6 % of the die (72.5 % of the usable area). Placement with these cells has not been run. Also from the Tiny Tapeout analog spec page: only ua[0] to ua[5] exist (4 are planned: vin+, vin-, rp, rn), metal 5 is not allowed, and `cap_side.gds` and `cap_vcm.gds` of layout1 use met5 pin lanes (8 and 2 shapes) and must be redrawn; the MOS vcm capacitor uses metal 1 and 2 only.
