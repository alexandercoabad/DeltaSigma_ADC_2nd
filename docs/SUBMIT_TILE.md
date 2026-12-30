# Submitting the 2x2 3.3 V tile (29 Dec 2026)

What is in this folder (drop into the repo root, it replaces `info.yaml` and `.github/workflows/gds.yaml`):

| file | what |
|---|---|
| `gds/tt_um_alexandercoabad_dsm2_adc.gds` | `layout/top/top_routed.gds` of the routing session, finalized by `tools/finalize_tile.py` |
| `lef/tt_um_alexandercoabad_dsm2_adc.lef` | the 2x2 analog tile LEF (54 pins, the same template as the first-order tile) with the macro renamed |
| `def/tt_analog_2x2_3v3.def` | the Tiny Tapeout analog 2x2 3v3 template, unchanged |
| `src/project.v` | port stub for the flow (the real design is the GDS) |
| `info.yaml` | `Analog`, `tiles: 2x2`, `analog_pins: 4`, `uses_vapwr: true`, new pinout |
| `.github/workflows/gds.yaml` | `custom_gds` flow (GDS, LEF, precheck, viewer), same as the first-order tile |
| `docs/info_cic3_1x1.yaml`, `docs/gds_cic3_1x1.yaml.txt` | the previous 1x1 decimator `info.yaml` and workflow, kept for reference |

## What `finalize_tile.py` changed in the routed GDS
1. Top cell renamed `tt_um_alexandercoabad_dsm_adc` -> `tt_um_alexandercoabad_dsm2_adc` (the first-order tile already uses the old name, two projects must not share a module name).
2. One met4 shape stuck out of the tile by 10 nm at the top edge (x 75.75 to 76.165 um, y 225.76 to 225.77). It is clipped to the 225.76 um boundary.
3. Pin-purpose shapes (71/16) and pin labels (71/5) were missing. They are added for all 54 template pins (the tile pad shapes already existed on 71/20).
Everything else is untouched.

## Checked here
- KLayout `sky130A_mr` deck (feol, beol, offgrid) on the finalized GDS: 0 items in all three (`docs/drc_final.txt`).
- No met5 / via4 (72/20, 71/44) in the GDS.

## NOT checked here (the GitHub run decides)
- Tiny Tapeout precheck (this is what the `precheck` job runs), Magic DRC, antenna rules.
- LVS with devices, parasitic extraction, any simulation of the laid-out loop. The routing session verified only that the pins of every net are joined as listed (48 nets), not that the netlist is right.
- Power wires are 0.34 um (no straps): IR drop and electromigration unchecked.

## Result (30 Dec 2026)
The GitHub precheck passed 19 of 19: run #202 (commit 0b3b684) and, after the 22 unused outputs were routed to VGND, run #216 (commit a1c96f3, `ci` run #215 also green). The precheck and its Magic DRC listed above under "NOT checked here" are therefore answered (antenna rules are not reported separately); LVS with devices, extraction and simulation are still not done.

## If a job fails
- `fpga.yaml` (if it exists in the repo) builds from `info.yaml` and does not support analog projects: disable it (rename to `fpga.yaml.disabled`).
- `test.yaml` runs the old 1x1 decimator RTL test from `test/`: it is independent of `info.yaml` and can stay.
- A precheck message about boundary or pins: send me the log.
