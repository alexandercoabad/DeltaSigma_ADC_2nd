# Candidate: your passing tile (run #202) plus the GND tie-offs

`gds/tt_um_alexandercoabad_dsm2_adc.gds` = my `top_routed.gds` (now with the 22 unused tile outputs uo_out[2..7], uio_out[0..7], uio_oe[0..7] routed to VGND, as the analog spec asks) passed through your `tools/finalize_tile.py` (rename, clip, pin labels, CMFB pfet nwell fix).
`layout/top/netlist_top.py` has the tie-off rows added (one line); `pins.csv`, `nets.csv`, `top_routed.gds` are the matching outputs.

Checked here: KLayout sky130A_mr feol 0, beol 0, offgrid 0 on the finalized GDS; my metal connectivity check: 48 nets, 0 problems (the 22 ties are in the gnd net); no met5, no via4; top cell and boundary as in your GDS.
Found: the GDS of run #202 does NOT tie these 22 outputs (they are separate floating pins); the precheck does not test for it.
NOT checked: the Tiny Tapeout precheck on this version (run it before replacing the passing GDS), Magic DRC, LVS with devices, extraction. Keep run #202's GDS as the fallback.
