# 3.3 V tile LVS (submitted GDS, decimator black-boxed)
- lvs_tile.out: top-level hierarchical netgen LVS, block subckts vs pins.csv/placement.csv: match uniquely (38 instances, 43 nets). Circular for block internals.
- neg_*.out: 5 injected faults, all detected.
- lvs_cmfb.out: tile cmfb cell vs cmfb_half_sch_v3a: DOES NOT MATCH. The body (nwell) of the 4 core pfets (sky130_fd_pr__pfet_g5v0d10v5_TRN9GB) is isolated after the precheck nwell fix; the schematic ties it to the source net.
- Not covered: decimator macro (black box), assumption A for xcf1..4, resistor length.
