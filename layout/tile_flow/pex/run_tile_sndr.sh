#!/bin/sh
# Post-layout SNDR of the tile modulator netlist.  10 Gohm out-g path in the testbench as in the SMACD runs.
# ONE job at a time (the cloud machine's two vCPUs do not run two ngspice jobs at full speed); about 50 min per tt/ss run, ff at TSTEP_DIV=100 about twice that.
cd "$(dirname "$0")"
export SKY130PR=${SKY130PR:-$HOME/openeda/skywater-pdk-libs-sky130_fd_pr} LEAK=1e10 TAG=_r1e10
python3 tb_top_sndr.py pexp tt 27 3.3 4096 > sndr_tile_pexp_tt.log 2>&1
python3 tb_top_sndr.py pexn tt 27 3.3 4096 > sndr_tile_pexn_tt.log 2>&1
python3 tb_top_sndr.py pexp ss 125 3.0 4096 > sndr_tile_pexp_ss.log 2>&1
TSTEP_DIV=100 python3 tb_top_sndr.py pexp ff -40 3.6 4096 > sndr_tile_pexp_ff.log 2>&1
