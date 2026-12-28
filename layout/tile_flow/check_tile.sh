#!/usr/bin/env bash
# Re-check of the submitted tile (gds/tt_um_alexandercoabad_dsm_adc.gds): no met5/via4, KLayout official deck, Magic DRC, flat Magic extraction + Netgen LVS + 6 fault-injected references.
# usage: layout/tile2x2/check_tile.sh [step]   steps: m5 klayout magic lvs (default: all).  needs tools/setup_open_pdks.sh, klayout, netgen-lvs.  results in layout/tile2x2/check/
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT PDK=sky130A; export PATH=$HOME/openeda/magicinst/bin:$PATH
G=$(cd ../../gds && pwd)/tt_um_alexandercoabad_dsm_adc.gds; TOP=tt_um_alexandercoabad_dsm_adc; mkdir -p check; S=${1:-all}
RC=$PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc
if [ $S = all ] || [ $S = m5 ]; then
cat > check/m5.py <<'P'
import pya
l = pya.Layout(); l.read(src); t = l.top_cell()
for (a, b) in ((72, 20), (72, 16), (72, 5), (71, 44)):
    i = l.find_layer(a, b); n = 0 if i is None else pya.Region(t.begin_shapes_rec(i)).count()
    print("layer %d/%d shapes: %d" % (a, b, n))
P
klayout -b -r check/m5.py -rd x=1 -rd src=$G 2>&1 | tail -4 | tee check/m5.out || true
fi
if [ $S = all ] || [ $S = klayout ]; then
klayout -b -r $PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc -rd input=$G -rd topcell=$TOP -rd report=$PWD/check/klayout.lyrdb -rd feol=true -rd beol=true -rd offgrid=true -rd thr=2 > check/klayout.log 2>&1
echo "KLayout official deck items: $(grep -c '<item>' check/klayout.lyrdb)"
fi
if [ $S = all ] || [ $S = magic ]; then
cat > check/drc.tcl <<T
gds read $G
load $TOP
select top cell
drc style drc(full)
drc check
drc catchup
set n [drc count total]
puts "TOPDRC_TOTAL \$n"
puts [drc listall why]
quit -noprompt
T
(cd check && magic -dnull -noconsole -rcfile $RC drc.tcl < /dev/null > magic_drc.log 2>&1); grep -E "Total DRC errors found" check/magic_drc.log; fi
if [ $S = all ] || [ $S = lvs ]; then
cp ext_tile.tcl check/; sed -i "s#gds read tile.gds#gds read $G#" check/ext_tile.tcl
(cd check && magic -dnull -noconsole -rcfile $RC ext_tile.tcl < /dev/null > ext.log 2>&1)
PORTS=$(python3 - <<'P'
import re
s=open('lvs/tile_sch.spice').read(); m=re.search(r'^\.subckt tt_um_alexandercoabad_dsm_adc (.*)$',s,re.M); print(m.group(1))
P
)
{ echo "* extracted tile, flat"; echo ".subckt $TOP $PORTS"; grep -v -E '^\*|^\.end|^\.subckt' check/tile_ext.spice | sed 's/sky130_fd_pr__special_nfet_01v8/sky130_fd_pr__nfet_01v8/'; echo ".ends"; } > check/tile_flat.spice
SETUP=$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl
# Magic extracts the 4 latch nfets of every dfxtp_2 (360 devices) as special_nfet_01v8, the PDK cell SPICE has nfet_01v8: renamed above (same normalisation as layout/adc_top/lvs.sh)
run() { rm -f $2; netgen-lvs -batch lvs "check/tile_flat.spice $TOP" "$1 $TOP" $SETUP $2 > /dev/null 2>&1
  [ -s $2 ] || { echo "NETGEN DID NOT RUN ($2)"; exit 2; }
  if grep -qiE "mismatch|property error|do not match|Netlists do not|no matching" $2 || ! grep -q "Circuits match uniquely" $2; then return 1; else return 0; fi; }
if run lvs/tile_sch.spice check/lvs.out; then echo "LVS: MATCH"; grep -E "Number of (devices|nets)" check/lvs.out | head -2; else echo "LVS: FAIL"; fi
for r in lvs/ref/neg_*.spice; do n=$(basename $r .spice)
  if run $r check/lvs_$n.out; then echo "negative test $n NOT detected"; else echo "negative test $n detected"; fi; done
fi
if [ $S = all ]; then
  FAIL=0
  grep -q "shapes: [1-9]" check/m5.out 2>/dev/null && FAIL=1
  [ "$(grep -c '<item>' check/klayout.lyrdb)" = 0 ] || FAIL=1
  grep -q "Total DRC errors found: 0" check/magic_drc.log || FAIL=1
  grep -q "Circuits match uniquely" check/lvs.out || FAIL=1
  for r in lvs/ref/neg_*.spice; do n=$(basename $r .spice); grep -q "Circuits match uniquely" check/lvs_$n.out && FAIL=1; done
  if [ $FAIL = 0 ]; then echo "TILE CHECK: PASS"; else echo "TILE CHECK: FAIL"; exit 1; fi
fi
