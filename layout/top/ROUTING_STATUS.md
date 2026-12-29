# Top routing (29 Dec 2026, rerun on the met5-free placement): KLayout DRC 0, 48 nets connected

Run (from this folder, needs top_placed.gds, pins.csv, nets.csv, blocks/ as before): `python3 -I route_top.py` (20 s), `python3 -I check_conn.py`, `bash rundrc.sh top_routed`.
`iterate.py` is the repair loop that produced `ban.json` (route, check, DRC, ban the pin-access stacks that cause a marker, repeat); with the shipped `ban.json` one `route_top.py` run reproduces `top_routed.gds`.

## Result (KLayout sky130A_mr deck, `thr=2`, top cell tt_um_alexandercoabad_dsm_adc)
| file | feol | beol | offgrid |
|---|---|---|---|
| top_placed.gds | 0 | 0 | 0 |
| top_routed.gds (before this session: feol 15, beol 490) | 0 | 0 | 0 |

`check_conn.py` (new): metal-only extraction of the flattened GDS (li1..met4 with their cuts, no devices). Every pin of every net in pins.csv lies on one extracted net (no open) and no two nets share one (no short): 48 nets, 0 problems. The same check on top_placed.gds shows no shorts and the expected opens. Via3 over a MIM top plate (capm) is treated as landing on the plate, not on the met3 bottom plate beneath it.

## What was wrong and what changed
1. Pad shapes. The deck flags a via enclosure error where two ADJACENT sides of a pad are both below 0.085 um (via.5a, m2.5, via2.5, m1.5). The old pads had short sides next to each other. Pads are now rectangles with the short sides opposite (long side 0.09 um enclosure, short side 0.065 um). This removed about 340 of the 493 markers.
2. Unused pin-access stacks. Large pins got up to four access stacks and all were drawn, the unused ones as isolated met3 pads (m3.6, 0.24 um2). Only stacks on a routed path are drawn now; the few remaining small met3/met4 polygons are grown (area fix).
3. MIM capacitors. met3 stays 1.2 um from the met3 bottom plate of the MIM capacitors (capm.2b_a) and 0.4 um from wide met3 (m3.3cd): added as router obstacle. This removed the 13 FEOL markers.
4. Notches. A wire next to a pin of its own net left gaps under 0.3 um (m3.2, m1.2); these notches inside one polygon are filled (9 fills, same net only).
5. Stack repair loop (`iterate.py`, `ban.json`): 70 stack positions that caused markers are banned; if every position of a terminal is banned, the best banned one is used.

## NOT done / limits (read before relying on this)
- No LVS with devices and no parasitic extraction. check_conn proves that the pins listed in pins.csv are joined as listed; it does not prove that pins.csv is the right netlist (it comes from netlist_top.py; assumption A there: which CMFB half belongs to which integrator) nor that the blocks work together.
- Power and EM: vdda, vddl and gnd are routed with the same 0.34 um wires as signals, no straps, no widening; the VAPWR stripe at the tile is reached by one thin wire. IR drop and electromigration are not checked.
- Unused outputs of the tile (uo_out[2..7], uio_out[0,1], uio_oe except [7]) are not tied to GND yet (the spec asks for it); the macro pins uio_out[2..7], uio_oe[7] are used for the clock phases.
- met5: top_placed.gds (with your met5-free cap_side) and top_routed.gds contain no met5 (72/20) and no via4 (71/44), checked in the GDS.
- The final precheck (Tiny Tapeout tooling), the Magic DRC of the whole top and the antenna rules were not run. A Magic DRC run on the flat top was started but its output was not interpretable (it reports per-cell counts), so it is not used.
- Routing uses met3 and met4 over the blocks with a 0.68 um grid; coupling between the clock-phase wires (up shifter outputs, 5 to 6 nets of about 150 to 300 um) and the analog nodes has not been looked at.
Rerun on top_met5free (cap_side without met5): top_placed and top_routed feol 0 beol 0 offgrid 0; check_conn 48 nets 0 problems. tile_template.lef now also has the three power stripes (needed by netlist_top.py).
