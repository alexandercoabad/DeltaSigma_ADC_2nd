# 3.3 V second-order tile: status on 30 Dec 2026

## Where it stands
| item | state |
|---|---|
| tile | 2x2 analog 3.3 V, 319.24 x 225.76 um, top module `tt_um_alexandercoabad_dsm2_adc`, 4 analog pins (ua[0] vinp, ua[1] vinn, ua[2] vrp, ua[3] vrn), SDO and FS on uo_out[0..1] |
| contents | 4 OTAs, 20 sampling switches (8/24), 2 cap_side arrays, 4 CMFB halves (1 Mohm sense resistor inside), 2 pF MOS vcm capacitor, vcm replica, comparator, level shifters, 4 up shifters, CIC3 macro `tt_um_cic3_decimator` (161.0 x 111.52 um, 1.8 V) |
| placement and routing | 39 blocks placed; 48 nets routed, 22 unused outputs tied to VGND, KLayout DRC 0, metal-only connectivity check: no open, no short |
| Tiny Tapeout precheck | passed 19 of 19: `gds` run #216 (commit a1c96f3, submitted GDS with the 22 unused outputs tied to VGND), `ci` run #215 green; run #202 (commit 0b3b684) passed before the ties |
| decimator 1x1 | passed, runs #150, #152, #157 (168 flip-flops, 11,981 um2, 72.6 % of the core, worst hold slack +0.116 ns, precheck 19/19, gl_test 5/5) |
| vcm capacitor | 2 pF; 0 to 5 pF give 85.5 to 87.8 dB output SNDR in simulation (V33_VCM_RESULTS.md) |

## Precheck history
- Run 7: only `nwell_urpm` failed. The nwell of the CMFB pfet `sky130_fd_pr__pfet_g5v0d10v5_TRN9GB` was 0.1 um from the urpm of the sense resistor (0.7 um needed), in all four CMFB halves.
- Run 8: my first fix trimmed the nwell only. That cut the n-tap guard ring out of the well and Magic DRC failed (nwell.1, diff/tap.17, diff/tap.19). I had run the KLayout FEOL deck and my own spacing check, not the whole-tile Magic DRC the precheck uses.
- Run #202 (no ties yet) and #216 (with ties): the right guard-ring bar of that pfet was removed and the well trimmed to 0.345 um beyond the new tap edge. All 19 checks pass. (`tools/finalize_tile.py` makes these changes, plus the cell rename, a 10 nm met4 clip and the pin-purpose shapes and labels.)
- 30 Dec, after LVS: that fix had left the nwell of the four CMFB core pfets floating (the parent cell's li1 contact on the removed bar no longer touched the ring). One li1 strap restores the tie; run #222 (commit af2b86d) passes 19 of 19, GDS md5 74860a7378b956b3feeb186af1cc5a11.
- Also: replacing `src/project.v` with the tile stub broke the RTL test job; the stub is now `src/tile_stub.v` and the custom_gds workflow points to it.

## What the pass does not show
- LVS covers the wiring and the CMFB cell only (decimator black-boxed, `layout/top/lvs/`); no parasitic extraction, no simulation of the laid-out tile. The loop has not been run with the laid-out comparator (a different design from the simulated latch), the 8/24 switch as drawn, or the routed wires.
- Power wires are 0.34 um with no straps: IR drop is small (about 100 mV worst case, 32 mV at ss/-40); the trunk current density is 3.8 to 4.6 mA/um at the worst-case DC current and is 68 % of the SkyWater tlef limit for met3 and met4 (6.8 mA/um at Tj = 90 C) but above the conservative community estimate (1.5 mA/um); see `V33_POWER_CHECK.md`.
- The CMFB pfet lost one n-tap guard-ring bar (body tie restored by a strap); the effect is not simulated.
- CMFB half to integrator assignment (A in netlist_top.py) is electrically irrelevant: the four cells are identical (`V33_LVS_GAPS.md`). Coupling of the 150 to 300 um clock-phase wires into analog nodes is unchecked.
- The 12-bit statement stays: "at the 12-bit level in transistor-level simulation at 0.25 V per side, before mismatch, layout and silicon".

## Next
Extracted simulation of the tile (wiring and CMFB LVS done 30 Dec; decimator and block internals still open), then re-simulate the loop with the laid-out comparator and the 8/24 switch; check the power wiring.

## Layout parasitics in the loop (31 Dec 2026)

Tile extracted with Magic; capacitances added to the 3.3 V loop netlist. Workflow `dsm2-v33p` ran (18 of 18): the extracted C changes the output SNDR by -0.5 dB on average, within seed noise (see `docs/V33_PEX_LOOP.md`). DC sweep (dsm2-v33i, 55 jobs): INL at most 0.34 LSB (12 bit), gain error -0.9 to -1.7 %. Still open: wire resistance, the OTA/switch/latch internals, the layout comparator.
