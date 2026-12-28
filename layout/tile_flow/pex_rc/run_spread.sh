#!/bin/sh
# SNDR of the tile netlist (pexp, wiring C, junction areas, tt) at three other coherent input bins: an independent-sample spread for the single 4096-point runs.
cd "$(dirname "$0")"; export SKY130PR=${SKY130PR:-$HOME/openeda/skywater-pdk-libs-sky130_fd_pr} LEAK=1e10
for b in 9 5 11; do FINBIN=$b TAG=_bin$b python3 tb_top_sndr.py pexp tt 27 3.3 4096 > sndr_spread_bin$b.log 2>&1; done
echo DONE > run_spread.done
