#!/usr/bin/env bash
# 1.8 V comparator: build, flat Magic DRC, KLayout DRC, LVS with negative tests. Prints "COMP CHECK: PASS" only if all is clean.
cd "$(dirname "$0")"; rc=0
bash build.sh > build.out 2>&1 || { cat build.out; echo "COMP CHECK: FAIL (build)"; exit 1; }
grep -h "^{\|width" build.out | tail -1
n=$(grep -h "DRC_COUNT" build/drc_comp18.log | sed 's/.*DRC_COUNT: *//'); [ -z "$n" ] && echo "Magic DRC (flat): clean" || { echo "Magic DRC: $n"; rc=1; }
python3 make_neg.py && bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
rm -f build.out klayout.log; [ $rc = 0 ] && echo "COMP CHECK: PASS" || echo "COMP CHECK: FAIL"; exit $rc
