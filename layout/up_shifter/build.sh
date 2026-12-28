#!/usr/bin/env bash
set -e; cd "$(dirname "$0")"; export PDK=sky130A PDK_ROOT=${PDK_ROOT:-$HOME/openeda/pdk/share/pdk} PATH=$HOME/openeda/magicinst/bin:$PATH
rm -f lvl_up.mag lvl_up.ext lvl_up.gds lvl_up_ext.spice sky130_fd_pr__*.mag sky130_fd_pr__*.ext n?.mag p?.mag n?.ext p?.ext
magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc make_up.tcl < /dev/null > run.log 2>&1
grep -E "^(DEV|built|DRC_|SIZE_UM|EXTRACTED)|rror" run.log | head -30
