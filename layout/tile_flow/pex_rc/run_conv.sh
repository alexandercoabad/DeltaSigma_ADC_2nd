#!/bin/sh
# time-step sensitivity of the tile netlist pexp (TT, 4096 samples): T/25 (coarser) against T/50 (56.39 dB).  T/100 stops at 1.518 ms of 4.06 ms with 'timestep too small' (twice, reltol 1e-4 and 1e-5), so the refinement test cannot be made that way.
cd "$(dirname "$0")"; export SKY130PR=${SKY130PR:-$HOME/openeda/skywater-pdk-libs-sky130_fd_pr} LEAK=1e10 TSTEP_DIV=25
TAG=_dt25 python3 tb_top_sndr.py pexp tt 27 3.3 4096 > conv3_pexp.log 2>&1
echo DONE > run_conv.done
