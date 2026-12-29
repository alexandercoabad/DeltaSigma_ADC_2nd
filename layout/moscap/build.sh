#!/usr/bin/env bash
# Build one MOS-cap cell: W=.. L=.. NF=.. NR=.. NAME=.. bash build.sh   (needs magic, netgen-lvs, klayout python module, ngspice, SKY130PR for the capacitance measurement)
set -e; cd "$(dirname "$0")"; export PDK=sky130A PDK_ROOT=${PDK_ROOT:-$HOME/openeda/pdk/share/pdk} PATH=$HOME/openeda/magicinst/bin:$PATH
export NAME=${NAME:-moscap} W=${W:-28} L=${L:-4} NF=${NF:-6} NR=${NR:-1}
bash try.sh
printf '.subckt %s vcm gnd\nXM0 gnd vcm gnd gnd sky130_fd_pr__nfet_g5v0d10v5 w=%s l=%s nf=1 m=%s\n.ends\n' $NAME $W $L $((NF*NR)) > ${NAME}_sch.spice
SCH=${NAME}_sch.spice ./lvs.sh
python3 -I - <<PY
import klayout.db as pya
l=pya.Layout(); l.read("$NAME.gds"); b=l.top_cell().bbox(); print("GDS bbox %.3f x %.3f um = %.1f um2"%(b.width()/1e3,b.height()/1e3,b.width()*b.height()/1e6))
for n,(a,d) in {'met3':(70,20),'met4':(71,20),'met5':(72,20)}.items():
    i=l.find_layer(a,d); print(n, 0 if i is None else sum(1 for _ in l.top_cell().begin_shapes_rec(i)))
PY
D=$PDK_ROOT/sky130A/libs.tech/klayout/drc/sky130A_mr.drc
for opt in feol beol offgrid; do rm -f kl_$opt.xml; klayout -b -r $D -rd input=$NAME.gds -rd report=kl_$opt.xml -rd $opt=true -rd thr=2 -rd topcell=$NAME >/dev/null 2>&1
  python3 -c "import re;t=open('kl_$opt.xml').read();print('KLayout $opt: %d items'%len(re.findall('<item>',t)))"; done
python3 cap_meas.py ${NAME}_ext.spice $((W*L*NF*NR))
