# layout1 (28 Dec 2026): first cells and the block netlist of the second-order 3.3 V tile

All checks below were run in my sandbox (Magic sky130A `drc(full)`, KLayout `sky130A_mr.drc` FEOL/BEOL/offgrid, Netgen LVS with fault injections). No parasitic-extracted loop simulation yet.

| item | size (um) | Magic DRC | KLayout | LVS vs schematic | fault injections (must fail) |
|---|---|---|---|---|---|
| `tg_x1/tg_x1_mf` switch, nfet 8/0.5 (1 finger), pfet 24/0.5 (3 fingers of 8) | 7.99 x 10.97 = 88 um2 | 0 | 0 items | PASS | nfet width, en/enb swapped: both detected |
| `cap_side/cap_side` one side of the loop, caps set E: 39 unit MIM caps of 7.7 x 7.7 um (about 0.125 pF each): Cs1 7, Ci1 20, Cs2 4, Ci2 8 units | 109.58 x 44.02 = 4,824 um2 | 0 | 0 items | MATCH | unit moved between caps, plates swapped, wrong size: all three detected |
| `cap_vcm/cap_vcm` 10 units of 22.2 x 22.2 um (about 1 pF each), top = vcm, bottom = gnd | 50.42 x 125.79 = 6,342 um2 | 0 | 0 items | MATCH | plates swapped: detected |
| `tile2x2_2nd/topdef2.py`, `check_netlist.py` | 46 instances, 51 nets, 275 pin connections | | | netlist check: 0 errors | |

## Findings that change the earlier numbers
- Capacitor area. The extra rules (capm 1.34 um from a neighbour's metal3, the capm inset 0.2 um in its own plate) force a pitch of 11.0 x 9.3 um for the 7.7 um unit: 840 um2 per pF, not 730. One side is 4,824 um2 (floorplan v0 used 3,588), both sides 9,650 um2. The 10 pF vcm capacitor drawn as 2 x 5 units is 6,342 um2 (v0: 7,200 as a box).
- Extracted parasitics of the side array (`cap_side_para.spice`, no routing resistance): each capacitor carries about +5.3 % extra coupling between its own plates (Cs1 +46 fF on 0.87 pF, Ci1 +135 fF on 2.49 pF, Cs2 +26 fF on 0.50 pF, Ci2 +53 fF on 1.00 pF), the same fraction on all four, so the ratios hold. Capacitance to substrate: virtual-ground plates g1 32 fF, g2 12 fF; output plates o1 64 fF, o2 26 fF; Cs bottom plates 22 and 12 fF; Cs top plates 12 and 6 fF. These are the numbers to put into the extracted loop simulation.
- The PDK model gives 124.4 fF for the 7.7 um unit (area term 2.0 fF/um2 plus a 0.19 fF/um perimeter term, 4.7 % of the total at this size; 1.7 % at 22.2 um). The total is therefore 4.7 % off the nominal sum of the areas, in the same way for all four capacitors.
- The existing `levelshift` cell is a DOWN shifter (3.3 V to 1.8 V). The six clock phases and cc come from the 1.8 V clock generator inside the decimator macro and need seven UP shifters (1.8 V to 3.3 V), which do not exist yet. Only the comparator output uses the existing cell.
- The CMFB needs 4 sense resistors (two per integrator), not 8 as in floorplan v0.
- The existing comparator `comp_compact` is a StrongARM with a NOR latch at other sizes than the latch in the loop simulation (`sim/dsm2_fd.py`, real_latch); the loop has to be re-simulated with the comparator netlist as laid out. The same applies to the switches: the simulation used 8/24, the first-order tile only had 4/12 (now drawn).

## Known limits of the capacitor arrays
Not common-centroid (each capacitor is one or more whole columns); one empty slot (Cs1 uses 7 of 8 slots), no dummy units, no guard ring; pins are labels on metal5 lanes (top lane: cs1_t, ci1_g, cs2_t, ci2_g; bottom lane: cs1_b, ci1_o, cs2_b, ci2_o), no routing to a tile yet. `ext_para` has no routing resistance.

## Not done yet
Seven up level shifters; CMFB inverter and 1 MOhm sense resistor (PDK sheet resistance not looked up); tile netlist to tile layout (`topdef2.py` has no positions, `top_route.py` is not adapted); post-layout simulation. `floorplan_v0.*` is outdated (see above): it still shows 8 resistors, the 3,588 um2 capacitor boxes and the 208 um2 down shifters as up shifters.

## Re-run
`PATH=$HOME/openeda/magicinst/bin:$PATH PDK_ROOT=$HOME/openeda/pdk/share/pdk`. Switch: `NAME=tg_x1_mf WN=8 WP=24 NFN=1 NFP=3 bash tg_x1/build_mf.sh`, then `NAME=tg_x1_mf bash tg_x1/lvs_mf.sh`. Capacitors: in a `build/` folder run `gen.tcl` (and `gen22.tcl`) in Magic to create the unit cells, then `python3 -I gen_cap_side.py` (side array; for vcm: `UW=22.2 ROWS=5 OUT=cap_vcm GRP="vcm,10,2" python3 -I gen_cap_side.py`), then `drc.tcl`, `ext.tcl`, `gds.tcl`, `ext_para.tcl` with the cell name changed.
