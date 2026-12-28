#!/usr/bin/env bash
# LVS of lvl_up against lvl_up_sch.spice (Netgen, sky130A setup); exit 0 = PASS.  Run build.sh first.
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}
netgen-lvs -batch lvs "lvl_up_ext.spice lvl_up" "lvl_up_sch.spice lvl_up" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl lvl_up_lvs.out >/dev/null 2>&1
v=PASS; grep -q "Circuits match uniquely" lvl_up_lvs.out || v=FAIL
grep -qiE "mismatch|property errors|do not match|no matching" lvl_up_lvs.out && v=FAIL
echo "LVS_VERDICT: $v"; [ $v = PASS ]
