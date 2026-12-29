#!/usr/bin/env bash
# VAR=.. bash try.sh : generate, size, DRC rule counts
cd "$(dirname "$0")"; export PDK=sky130A PDK_ROOT=${PDK_ROOT:-$HOME/openeda/pdk/share/pdk} PATH=$HOME/openeda/magicinst/bin:$PATH
NAME=${NAME:-moscap}; rm -f $NAME.mag $NAME.ext $NAME.gds ${NAME}_ext.spice run.log
magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc make_moscap.tcl < /dev/null > run.log 2>&1
grep -E "^(SIZE_UM|DRC_COUNT|built|EXTRACTED)|rror" run.log
python3 - <<'PY'
import re
t=open('run.log').read(); m=re.search(r'DRC_COUNT.*?\n(.*?)\nSIZE_UM',t,re.S)
if m: print({r[:50]:len(re.findall(r'\{-?\d+ -?\d+ -?\d+ -?\d+\}',x)) for r,x in re.findall(r'\{([^{}]*)\} \{((?:\{[^{}]*\} ?)+)\}',m.group(1))})
PY
