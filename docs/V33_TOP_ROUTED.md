# 3.3 V tile: top layout routed, tied and through the precheck (29 and 30 December 2026)

Tile `tt_um_alexandercoabad_dsm2_adc`, 2x2 analog, 319.24 x 225.76 um, custom GDS flow (`gds/`, `lef/`, `def/tt_analog_2x2_3v3.def`, `src/tile_stub.v`).

## History of the checks
Attempts 7 and 8 are my numbering of the tile versions before run #202; 202, 215 and 216 are Actions run numbers.

| attempt / Actions run | commit | date | result |
|---|---|---|---|
| attempt 7 | | 29 Dec | only `urpm/nwell` failed: the nwell of the CMFB pfet `sky130_fd_pr__pfet_g5v0d10v5_TRN9GB` was 0.1 um from the urpm of the 1 MOhm sense resistor (0.7 um needed, four places, reported once because the cell is shared) |
| attempt 8 | | 29 Dec | `urpm/nwell` passed, Magic DRC failed (nwell.1, diff/tap.17, diff/tap.19): the first fix trimmed only the nwell, but the pfet has an n-tap guard ring bar on its right side and the nwell edge must stay 0.33 um beyond the tap |
| run #202 | 0b3b684 | 29 Dec | **19 of 19 pass.** Second fix: right guard ring bar removed (65/44 clipped at x 4.78 um, nsdm at 4.905, li1 at 4.90, licon and mcon beyond 4.78 removed), nwell and hvi trimmed to x <= 5.125 um (cell coordinates) |
| run #215 | a1c96f3 | 30 Dec | `ci` passes |
| run #216 | a1c96f3 | 30 Dec | **19 of 19 pass** (gds 54 s, precheck 2 min 17 s, viewer 20 s) with the 22 unused outputs tied to VGND; the CMFB pfet nwell was still floating (found by LVS afterwards) |
| run #221 (`ci`) / #222 (`gds`) | af2b86d | 30 Dec | `ci` green; **19 of 19 pass** (gds 55 s, precheck 1 min 59 s, viewer 15 s) with the CMFB body-tie strap; GDS md5 74860a7378b956b3feeb186af1cc5a11 |

Checks in the precheck: Magic DRC, Magic LEF read, KLayout FEOL, BEOL, offgrid, pin label overlapping drawing, zero area, KLayout checks, pin, boundary, power pin, layer, cell name, urpm/nwell, hvtp/nwell, lvtn/nwell, special CL, analog pin, Verilog syntax.

## What was done to the layout
- Blocks (39) placed without overlaps, smallest gap 2.01 um, clear of the power stripes; `cap_side` redrawn with met4 lanes (Tiny Tapeout forbids met5), LVS of the redrawn cell against its schematic matches (8 pins), a short and a cut in the lanes both fail LVS.
- Routing: 48 nets, no met5, no via4; KLayout sky130A_mr feol 0, beol 0, offgrid 0; a metal-only connectivity check finds 0 problems.
- `tools/finalize_tile.py`: renames the top cell, clips a 10 nm met4 overshoot, adds pin-purpose shapes and labels for the 54 LEF pins, applies the CMFB pfet nwell and guard ring fix.
- Tie-off (30 Dec): `uo_out[2..7]`, `uio_out[0..7]`, `uio_oe[0..7]` (22 pins) routed to VGND. The GDS of run #202 left them as separate floating pins; the precheck does not test this. The GDS of run #216 has the same MD5 as the tie-off candidate (`ties.zip`), checked before the push with KLayout feol 0, beol 0, offgrid 0 and the connectivity check (48 nets, the 22 ties in the gnd net, 0 problems). The run #202 GDS stays the fallback.

## LVS (30 December 2026)
Magic extraction of the submitted GDS with the decimator macro reduced to its met4 pins, netgen against the real CMFB schematic (`cmfb_half_sch_v3a`) and against a netlist built from `layout/top/pins.csv` and `placement.csv` (`layout/top/lvs/`).
- First pass (GDS of run #216): whole tile matched, 5 injected faults all caught, but the CMFB cell did **not** match its schematic: the nwell of the four core pfets was floating. The nwell-to-urpm fix had cut the ring li1 105 nm short of the parent cell's li1 and contact on the removed bar. DRC, the connectivity check and the precheck do not see this.
- Fix: one li1 strap in the pfet cell (x 4.85 to 5.10 um, y 0.955 to 3.595 um, `tools/fix_cmfb_body_tie.py`, also in `tools/finalize_tile.py`). XOR against the previous GDS: li1 only, 4 places, 2.4 um2. After it: CMFB matches its schematic uniquely, whole tile matches uniquely (43 nets; the TRN9GB pfet flattened in both netlists, because netgen's hierarchical match of that subcell failed on pin symmetry); KLayout feol, beol, offgrid 0; Magic DRC clean; precheck 19 of 19 (run #222).
- Limits: the whole-tile compare reuses the same block cells on both sides, so block internals other than the CMFB were not re-compared with schematics (they are XOR-identical to the standalone block GDS that were LVS-checked); the 22 tied outputs are merged into VGND. The other gaps were closed the same day (`docs/V33_LVS_GAPS.md`): the decimator macro is XOR-identical to the hardened macro whose own flow LVS passed (0 differences); fault injection repeated on the final netlist, all 5 faults caught; the CMFB-to-integrator assignment is electrically irrelevant (identical cells, matches `dsm2_fd.py`); resistor length is not compared by netgen and was checked from the extraction (17.43 um).

## Not done
- Parasitic extraction of the tile; LVS of block internals other than the CMFB (the decimator macro is covered by its hardening-flow LVS).
- The loop re-simulated with the laid-out comparator, the 8/24 switch and the routed wires.
- Power: IR drop checked (`docs/V33_POWER_CHECK.md`): worst OTA supply plus ground loss about 100 mV at 2 mA (ff/125 C), about 32 mV at the ss/-40 current. **Electromigration open:** the 0.34 um trunks leaving the stripes carry 3.8 to 4.6 mA/um at the worst-case DC current (1.5 mA/um or less at ss/-40); compare with the SkyWater DC limits and widen about five trunk segments if needed.
- One n-tap guard ring bar of the CMFB pfet was removed to pass the nwell-to-urpm rule (the body tie is restored by the strap); the effect of the missing bar is not simulated.
- Which CMFB half belongs to which integrator is an assumption.
- Coupling of the 150 to 300 um clock-phase wires into analog nodes is unchecked.
- A passing precheck is a rule check, not a proof that the circuit works.

## Lesson
A fix is checked with the tool that decides (the whole-tile Magic DRC of the precheck), on the whole object, and first on a known-bad file to see that the check can fail. A local pass with a different deck is not the gate (run 8).
