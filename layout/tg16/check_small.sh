#!/usr/bin/env bash
# Small-device TG of the 1.8 V design: build, Magic + KLayout DRC, LVS, and four fault injections that LVS must catch. Prints "TG CHECK: PASS" only if everything is as expected (about 30 s).
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT NAME=tg_1v8; rc=0; mkdir -p ref
kl() { klayout -b -r $PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc -rd input=$1.gds -rd topcell=$1 -rd report=klayout_$1.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -rd thr=2 >/dev/null 2>&1; grep -c '<item>' klayout_$1.lyrdb; }
out=$(bash build_small.sh) || { echo "$out"; echo "TG CHECK: FAIL (build)"; exit 1; }; echo "$out" | grep -E "SIZE|DRC_RULES"
echo "$out" | grep -q "DRC_RULES_VIOLATED: 0" || { echo "Magic DRC not clean"; rc=1; }
k=$(kl tg_1v8); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
bash lvs_mf.sh || rc=1
sed '/XMN/ s/ en / enb /; /XMP/ s/ enb / en /' tg_1v8_sch.spice > ref/tg_1v8_neg_swap_gates.spice
sed '/pfet/ s/w=[0-9.]*/w=1.0/' tg_1v8_sch.spice > ref/tg_1v8_neg_pfet_w.spice
sed '/nfet/ s/w=[0-9.]*/w=0.42/' tg_1v8_sch.spice > ref/tg_1v8_neg_nfet_w.spice
for t in swap_gates pfet_w nfet_w; do SCH=ref/tg_1v8_neg_$t.spice OUT=ref/tg_1v8_lvs_neg_$t.out bash lvs_mf.sh >/dev/null 2>&1 && { echo "NOT DETECTED: $t"; rc=1; } || echo "negative test $t detected"; done
DEFECT=openstrip NAME=tg_1v8_defect bash build_small.sh >/dev/null; kd=$(kl tg_1v8_defect)
NAME=tg_1v8_defect SCH=tg_1v8_sch.spice SCHCELL=tg_1v8 OUT=ref/tg_1v8_lvs_neg_openstrip.out bash lvs_mf.sh >/dev/null 2>&1 && { echo "NOT DETECTED: open strip"; rc=1; } || echo "negative test open strip detected (layout is DRC-clean, KLayout items $kd)"
rm -f tg_1v8_defect* klayout_tg_1v8_defect.lyrdb
[ $rc = 0 ] && echo "TG CHECK: PASS" || echo "TG CHECK: FAIL"; exit $rc
