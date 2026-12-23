#!/usr/bin/env bash
# Standard-cell clock generator layout: build (lay_sc.py), flat Magic DRC, official KLayout DRC deck, extraction, Netgen LVS against clkgen_sc_ref.spice with negative tests.
# Prints "CLKGEN_SC CHECK: PASS" only if everything is clean.  Needs magic, klayout, netgen-lvs (as the other cells); run from anywhere.
cd "$(dirname "$0")"; export SCDIR=$PWD; rc=0
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
klayout -zz -r lay_sc.py > lay/build.out 2>&1 || { cat lay/build.out; echo "CLKGEN_SC CHECK: FAIL (build)"; exit 1; }
grep -h "^bbox\|^tracks\|^row widths" lay/build.out
cd lay
$MAGIC drc_sc.tcl < /dev/null > drc.log 2>&1
n=$(grep -h "DRC_COUNT" drc.log | sed 's/.*DRC_COUNT: *//;s/[{}]//g'); [ -z "$(echo $n)" ] && echo "Magic DRC (flat): clean" || { echo "Magic DRC: $n"; grep RULE drc.log; rc=1; }
klayout -b -r $PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc -rd input=$SCDIR/clkgen_sc.gds -rd topcell=clkgen_sc -rd report=$SCDIR/lay/klayout_sc.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -rd thr=2 > klayout.log 2>&1
k=$(grep -c '<item>' klayout_sc.lyrdb); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
$MAGIC ext_sc.tcl < /dev/null > ext.log 2>&1
python3 make_neg.py; klayout -zz -r make_open.py > /dev/null 2>&1; $MAGIC ext_open.tcl < /dev/null > /dev/null 2>&1
bash lvs.sh || rc=1
rm -f klayout.log; [ $rc = 0 ] && echo "CLKGEN_SC CHECK: PASS" || echo "CLKGEN_SC CHECK: FAIL"; exit $rc
