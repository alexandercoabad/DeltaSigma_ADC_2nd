#!/usr/bin/env bash
# vcm replica layout from scratch: PDK cells (Magic) -> scripted wiring (gen_vcm.py) -> DRC -> GDS -> extraction.
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
rm -rf build; mkdir build
export OTA_DEV=01v8 MP_W=5 MP_L=0.5 MP_NF=4 MN_W=5 MN_L=0.5 MN_NF=4 HP_W=5 HP_L=0.5 HP_NF=3 HN_W=5 HN_L=0.5 HN_NF=1   # point D: replica = 1/4 of the 80 um OTA
cat > vcm_replica_sch.spice <<'E'
* vcm replica, point D: 1/4 of the OTA (core 20/20 um L 0.5, header 15, footer 5), output tied to input (self-biased)
.subckt vcm_replica vcm vdda gnd en enb
XMhp rcp enb vdda vdda sky130_fd_pr__pfet_01v8 w=15 l=0.5
XMp  vcm vcm rcp  rcp  sky130_fd_pr__pfet_01v8 w=20 l=0.5
XMn  vcm vcm rcn  gnd  sky130_fd_pr__nfet_01v8 w=20 l=0.5
XMhn rcn en gnd gnd  sky130_fd_pr__nfet_01v8 w=5 l=0.5
.ends
E
cp gen.tcl drc_vcm.tcl ext_vcm.tcl gds_vcm.tcl build/
(cd build && timeout 120 $MAGIC gen.tcl < /dev/null > gen.log 2>&1)
python3 -I gen_vcm.py > build/gen_vcm.log
for s in drc_vcm ext_vcm gds_vcm; do (cd build && timeout 300 $MAGIC $s.tcl < /dev/null > $s.log 2>&1); done
cp build/vcm_replica.mag build/vcm_replica.gds ./
cp build/vcm_replica_layout.spice vcm_replica_ext.spice
grep -h "DRC_COUNT\|RULE" build/drc_vcm.log
