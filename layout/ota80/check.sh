#!/usr/bin/env bash
# Build + LVS (with negatives) + Magic DRC + KLayout DRC of the OTA core; prints "OTA CHECK: PASS" only if every verdict is clean. Used by .github/workflows/pipeline.yml.
cd "$(dirname "$0")"; rc=0
bash build.sh > build.out 2>&1 || { cat build.out; echo "OTA CHECK: FAIL (build)"; exit 1; }
magic_n=$(grep -h "DRC_COUNT" build/drc_ota.log | sed 's/.*DRC_COUNT: *//'); [ -z "$magic_n" ] && echo "Magic DRC: clean" || { echo "Magic DRC: $magic_n"; rc=1; }
bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
[ $rc = 0 ] && echo "OTA CHECK: PASS" || echo "OTA CHECK: FAIL"; exit $rc
