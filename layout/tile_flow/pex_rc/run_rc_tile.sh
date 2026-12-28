#!/bin/sh
# wire-R SNDR of the tile modulator, one ngspice job at a time.  rcsn (no junction areas) is the control matched to pexn tt (58.84 dB); rcs is matched to pexp tt (56.39 dB).
cd "$(dirname "$0")"
export SKY130PR=${SKY130PR:-$HOME/openeda/skywater-pdk-libs-sky130_fd_pr} LEAK=1e10 TAG=_r1e10
python3 tb_top_sndr.py rcsn tt 27 3.3 4096 > sndr_tile_rcsn_tt.log 2>&1
python3 tb_top_sndr.py rcs tt 27 3.3 4096 > sndr_tile_rcs_tt.log 2>&1
echo DONE > run_rc_tile.done
