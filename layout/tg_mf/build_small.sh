#!/usr/bin/env bash
# Small-device TG (1.8 V design): generate, DRC (Magic drc(full)), extract, GDS.  usage: [NAME=.. WN=.. WP=.. L=.. GAP=..] build_small.sh   (magic on PATH, PDK_ROOT set)
set -e; cd "$(dirname "$0")"; export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
export NAME=${NAME:-tg_1v8}
rm -f ${NAME}.mag ${NAME}.ext ${NAME}.gds ${NAME}_ext.spice ${NAME}_run.log sky130_fd_pr__*_*.mag sky130_fd_pr__*_*.ext
magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc make_tg_small.tcl < /dev/null > ${NAME}_run.log 2>&1
grep -E "^(ORIGINS|built|DRC_|RULE|SIZE_UM|EXTRACTED)" ${NAME}_run.log
