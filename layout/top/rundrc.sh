#!/bin/bash
# usage: bash rundrc.sh top_routed   (KLayout sky130A_mr deck: feol, beol, offgrid)
D=${DRC_DECK:-/tmp/claude-0/openeda/open_pdks/sky130/sky130A/libs.tech/klayout/drc/sky130A_mr.drc}
g=$1; mkdir -p drc
for opt in feol beol offgrid; do klayout -b -r $D -rd input=$g.gds -rd report=drc/${g}_$opt.xml -rd $opt=true -rd thr=2 -rd topcell=tt_um_alexandercoabad_dsm_adc >/dev/null 2>&1
python3 -I - <<PY
import re,collections
t=open('drc/${g}_$opt.xml').read()
its=re.findall(r'<item>.*?<category>\'?([^<\']*)\'?</category>',t,re.S)
print('$g $opt',len(its),dict(collections.Counter(its).most_common(14)))
PY
done
