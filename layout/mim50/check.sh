#!/usr/bin/env bash
# 50 pF vcm capacitor (50 unit MIM caps): build, Magic + KLayout DRC, LVS with four fault injections. Prints "VCMCAP CHECK: PASS" only if all is clean.
cd "$(dirname "$0")"; rc=0; mkdir -p ref
bash build.sh > build.out 2>&1 || { cat build.out; echo "VCMCAP CHECK: FAIL (build)"; exit 1; }
n=$(grep -h "DRC_COUNT" build/drc_cap.log | sed 's/.*DRC_COUNT: *//'); [ -z "$n" ] && echo "Magic DRC: clean" || { echo "Magic DRC: $n"; rc=1; }
python3 make_neg.py && bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
python3 -c "
import re;t=open('cap_array.gds','rb').read()" ; rm -f build.out
[ $rc = 0 ] && echo "VCMCAP CHECK: PASS" || echo "VCMCAP CHECK: FAIL"; exit $rc
