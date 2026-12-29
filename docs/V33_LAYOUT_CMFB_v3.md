# CMFB half cell, v3 (29 Dec 2026): tighter spacing, same circuit

Same schematic and devices as the second layout (`cmfb_layout2.zip`); only the spacings in the generator changed (defaults in `make_cmfb.tcl`, overridable by environment variables): resistor pitch `PR` 1.4 to 0.8 um, channel between the device rows `CHG` 5.5 to 2.5 um, gap between the header and core pfets `GAPHM` 3.0 to 2.0 um, gap between the core pfet and the resistor array `GAPR` 3.0 to 0.5 um.

| | layout 2 | v3 |
|---|---|---|
| bounding box of the final GDS | 37.56 x 31.40 um = 1,179 um2 | 28.66 x 28.685 um = 822 um2 (Magic reports 29.05 x 28.685 = 833 um2 including labels) |
| four halves | 4,715 um2 | 3,288 um2 |

## Checks (all run, `bash build.sh`; `try.sh` runs the generator, DRC and LVS only)
- Magic DRC: 0 reports. KLayout `sky130A_mr.drc` on `cmfb_half_final.gds`: FEOL 0, BEOL 0, offgrid 0 items. No met4 or met5.
- LVS (Netgen): PASS. Negative tests re-run on this version: header gate to vdda, core pfet body to vdda, nfet width 4 instead of 5, resistor end to vdda, all resistors at l = 12: all FAIL (detected). One segment at l = 20 instead of 17.43 still PASSES (LVS does not check resistor length, as before); the resistance is checked by simulation.
- Simulation (`sim_cmfb.py`): out-cm resistance of the extracted netlist 1.0019 MOhm, the same as the schematic. Trip point, schematic against extracted layout: ss 1.6039 / 1.6055 V, 63.1 / 63.4 uA; tt 1.6253 / 1.6274 V, 76.2 / 76.6 uA; ff 1.6456 / 1.6493 V, 90.8 / 91.4 uA. These equal the layout 2 results. No parasitic capacitance or resistance is extracted, so this checks devices and connections only.

## How far the spacings go
Swept with Magic DRC and LVS: `PR` 0.7 gives metal1 spacing errors (43 reports), so 0.8 is the smallest clean value I found (0.75 was also clean with `CHG` 2.0, but it is close to the edge and I did not use it). A header-to-core gap below 2.0 um gives HV nwell spacing errors (nwell.8), and 1.0 um also nwell.2a. `CHG` below 2.5 did not reduce the height (rails set it). Closer packing needs a different arrangement (not tried): sharing one cm column between the two halves of an integrator, or tucking the resistor segments into the empty area under the core pfet.

## Not covered (unchanged from layout 2)
RC extraction; matching of the two halves of an integrator; guard rings around the resistor array; pins are labels on m2/m3, not placed for the tile; the xhigh_po spread (+-10 to 20 %) and temperature coefficient; Tiny Tapeout-level checks. The closer resistor pitch (0.8 um) may add coupling between neighbouring segments, which is not extracted.
