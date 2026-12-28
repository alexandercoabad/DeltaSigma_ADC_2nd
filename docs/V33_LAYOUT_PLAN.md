# 3.3 V second-order loop: layout plan and floorplan v0 (28 Dec 2026)

Base: the first-order 3.3 V tile (repo DeltaSigma_ADC, `layout/tile2x2`: `topdef.py` data, `top_geom.py` placement and overlap check, `top_route.py` routing, `check_tile.sh`) and the cells in this repo's `layout/` (`ota80`, `vcm80`, `tg16`, `latch`, `mim50`, `clkgen_sc`, which are 1.8 V). The 3.3 V cells (`ota_core`, `comp_compact`, `levelshift`, `vcm_replica`, `tg_x0p5_mf`, `cap_array`, DRC and LVS clean in the first-order repo) are reused where the size matches.

## Floorplan v0 (`layout/tile2x2_2nd/floorplan_v0.py`, `.png`, `.json`)
Die 319.24 x 225.76 um (template `tt_analog_2x2_3v3.def`), power stripes at x 296 to 310 kept clear. Real GDS boxes for the decimator macro (161 x 111.52, same position and pins as in the first-order tile), 4 OTAs (50.93 x 41.11), comparator (69.91 x 38.63), vcm replica (25.74 x 37.19) and 8 level shifters (12.29 x 16.93). Placeholder rectangles for everything without layout. The script checks overlaps and the keep-out: none.

Sum of block boxes: 52,220 um2 = 72.5 % of the tile (real 31,652, placeholder 20,568). It is higher than the 64 to 69 % in V33_FLOORPLAN.md for three reasons found while placing:
1. The only laid-out OTA is the OTA_SCALE 0.5 core (2,094 um2); the budget used the 0.25 guess at the low end. v0 uses 4 x 2,094.
2. The 8 CMFB sense resistors (1 MOhm each) were not in the earlier budget. v0 reserves 8 x 330 um2 = 2,640 um2 as a placeholder. The 330 um2 is my assumption for a 1 MOhm high-resistance poly resistor with guard; I have not looked up the PDK sheet resistance. The sim showed 1 MOhm and 5 MOhm behave the same, so a smaller resistor value or an active sense should be tried before drawing 8 of them.
3. The simulated switches are nfet 8/0.5 and pfet 24/0.5 (`tg_scale` 16 x base 0.5/1.5); the only 3.3 V switch layout is `tg_x0p5_mf` at 4/12 (8 x 7 um). v0 reserves 9 x 10 um each for 20 switches (10 per side: sin, st1, sb2, st2 for two integrators and the two DAC switches); the 8/24 version has to be generated first (`make_tg_mf.tcl` takes the sizes from environment variables).
Free area outside the boxes is the routing budget: 27.5 % of the tile, plus the gaps between boxes. The capacitor and vcm rectangles use 730 um2/pF (placeholder, 78 x 46 per side, 124 x 58 for vcm).

## What the floorplan does not show
Routing (met1 to met4 only), pin assignment to ua[0..5], the signal flow between blocks, matching and symmetry of the two sides, guard rings and well spacing between thick-oxide blocks, and whether the single placement of the comparator beside the decimator leaves room for the level-shifter and clock routes.

## Steps, in order (each ends with a check you can run in Actions or locally with Magic and Netgen)
1. **Netlist of the tile.** Block-level netlist from `sim/dsm2_fd.py` (instances and nets), written as data like `topdef.py` NETS; pins of every block read from the GDS labels. Check: every pin used once, no floating nets. (about half a day)
2. **New cells.** (a) `tg_x1_mf` 8/24/0.5 from the existing generator; (b) capacitor arrays of set E (Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF; common unit about 0.125 pF; one array per side with dummies and common centroid) and the 10 pF vcm array; (c) CMFB stage (inverter pair 20 um, copy of the vcm replica geometry) and the sense resistor. Each cell: Magic DRC, KLayout deck, Netgen LVS with fault injections, as in `layout/README.md`. Check: DRC 0, LVS match, extracted capacitance within 2 % of target.
3. **Assembly and routing.** `topdef2.py`, `top_geom.py` (overlaps), `top_route.py` (routes), then tile DRC and tile LVS with `check_tile.sh`. Check: the same three checks as the first-order tile.
4. **Extraction.** Post-layout RC extraction of the tile (the first-order repo has `pex/` and `pex_rc/`) and the loop re-run with extracted parasitics at ss/-40 2.97 V and tt/125 3.3 V. This is the check that matters for set E: the 0.5 pF capacitor is the most exposed to routing parasitics.
5. **Submission.** `info.yaml` (`uses_3v3`), pinout, GDS/LEF through the Tiny Tapeout analog flow.

## Decisions I need from you before step 2
- OTA at scale 0.5 (laid out, 634 uA, 1.88 mW at ss/-40) or draw a 0.25 version (389 uA, saves up to 4,000 um2 of the 72.5 %; needs a new OTA layout and LVS).
- Cap set E (7,100 um2 for the loop, mismatch 2 % in the screen) or C (14,200 um2, does not fit with the other blocks at this packing).
- CMFB sense: keep 1 MOhm resistors (8 x 330 um2) or find a smaller value in simulation first.
Tools here: Magic runs in my sandbox (tech sky130A) and KLayout and ngspice are installed; Netgen is not, so LVS runs in your Actions.
