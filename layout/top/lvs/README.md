# 3.3 V tile LVS after the body-tie fix (decimator black-boxed)
- tile_ext.spice: Magic extraction (ext_tile.tcl) of the fixed GDS.
- lvs_cmfb.out: cmfb cell vs cmfb_half_sch_v3a: Circuits/Netlists match uniquely (body of the core pfet = own source).
- lvs_tile_flatpfet.out: whole tile vs the netlist built from pins.csv/placement.csv, with the TRN9GB pfet flattened in both (netgen's pin-symmetry handling fails to match that subcell hierarchically): match uniquely, 43 nets.
- Before the fix the cmfb compare failed (floating nwell). Not covered: decimator macro, assumption A for xcf1..4, resistor length.
