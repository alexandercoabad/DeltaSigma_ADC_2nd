#!/usr/bin/env bash
# LVS of moscap vs moscap_sch.spice (Netgen). Exit 0 = PASS.
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; NAME=${NAME:-moscap}; SCH=${SCH:-moscap_sch.spice}; OUT=${OUT:-${NAME}_lvs.out}
netgen-lvs -batch lvs "${NAME}_ext.spice $NAME" "$SCH $NAME" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl $OUT >/dev/null 2>&1
v=PASS; grep -q "Circuits match uniquely" $OUT || v=FAIL
grep -qiE "mismatch|property errors|do not match|Netlists do not|no matching" $OUT && v=FAIL
echo "LVS_VERDICT: $v ($NAME vs $SCH)"; [ $v = PASS ]
