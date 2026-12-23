#!/usr/bin/env bash
# 1.8 V comparator layout: PDK pcells (Magic) -> two-row placement and routing (lay18.py, gen_comp18.py) -> DRC -> GDS -> extraction.
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
python3 gen_sch.py; rm -rf build; mkdir build
python3 -I gen_comp18.py
for s in drc_comp18 ext_comp18 gds_comp18; do cp $s.tcl build/; (cd build && timeout 900 $MAGIC $s.tcl < /dev/null > $s.log 2>&1); done
cp build/comp18.mag build/comp18.gds ./; cp build/comp18_layout.spice comp18_ext.spice
grep -h "DRC_COUNT\|RULE" build/drc_comp18.log || true
(cd build && cp ../d2.tcl . 2>/dev/null; $MAGIC d2.tcl < /dev/null 2>&1 | grep "^RULE\|^BOX" > drc_boxes.txt) || true
