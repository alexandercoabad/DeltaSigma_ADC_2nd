#!/usr/bin/env bash
# Point-D switch (TG scale 16: nfet 8/0.15 as 2 fingers, pfet 24/0.15 as 4 fingers; 01v8): build, Magic DRC, KLayout official deck, LVS and four fault injections.
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT; rc=0; mkdir -p ref
N=tg_x16; export NAME=$N DEV=01v8 L=0.15 WN=8 NFN=2 WP=24 NFP=4
klayout_items() { klayout -b -r $PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc -rd input=$1.gds -rd topcell=$1 -rd report=klayout_$1.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -rd thr=2 >/dev/null 2>&1; grep -c '<item>' klayout_$1.lyrdb; }
expect_fail() { "$@" >/dev/null 2>&1 && { echo "  NOT DETECTED: $LABEL"; rc=1; } || echo "  detected: $LABEL"; }
./build_mf.sh | grep -E "SIZE|DRC_RULES"
k=$(klayout_items $N); echo "KLayout official deck items: $k"
[ "$(grep -c '^DRC_RULES_VIOLATED: 0' ${N}_run.log)" = 1 ] && [ "$k" = 0 ] || { echo "DRC NOT CLEAN"; rc=1; }
./lvs_mf.sh || rc=1
sed '/XMN/ s/ en / enb /; /XMP/ s/ enb / en /' ${N}_sch.spice > ref/${N}_neg_swap_gates.spice
sed '/pfet/ s/w=[0-9.]*/w=20/' ${N}_sch.spice > ref/${N}_neg_pfet_w20.spice
sed '/nfet/ s/w=[0-9.]*/w=4/' ${N}_sch.spice > ref/${N}_neg_nfet_w4.spice
for t in swap_gates pfet_w20 nfet_w4; do LABEL="schematic $t"; SCH=ref/${N}_neg_$t.spice OUT=ref/${N}_lvs_neg_$t.out expect_fail ./lvs_mf.sh; done
DEFECT=openstrip NAME=${N}_defect ./build_mf.sh >/dev/null; kd=$(klayout_items ${N}_defect)
LABEL="one pfet S/D strip unwired (KLayout items $kd)"; NAME=${N}_defect SCH=${N}_sch.spice SCHCELL=$N OUT=ref/${N}_lvs_neg_openstrip.out expect_fail ./lvs_mf.sh
rm -f ${N}_defect* klayout_${N}_defect.lyrdb
[ $rc = 0 ] && echo "TG16 CHECK: PASS" || echo "TG16 CHECK: FAIL"; exit $rc
