#!/usr/bin/env bash
# vcm replica (1/4 of the OTA, sizes from design/params.json): build, LVS with four negative tests, Magic + KLayout DRC, DC self-bias against the extracted OTA. Prints "VCM CHECK: PASS" only if all is clean.
cd "$(dirname "$0")"; rc=0
bash build.sh > build.out 2>&1 || { cat build.out; echo "VCM CHECK: FAIL (build)"; exit 1; }
n=$(grep -h "DRC_COUNT" build/drc_vcm.log | sed 's/.*DRC_COUNT: *//'); [ -z "$n" ] && echo "Magic DRC: clean" || { echo "Magic DRC: $n"; rc=1; }
python3 make_neg.py && bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
python3 bias_check.py | tee bias_check.txt
python3 - <<'P' || rc=1
l = [x.split() for x in open('bias_check.txt') if x[:2] in ('tt', 'ss', 'ff')]
w = max(abs(float(x[5])) for x in l); print('largest replica-OTA difference %.1f mV (limit 30 mV)' % w); raise SystemExit(0 if w < 30 else 1)
P
rm -f build.out; [ $rc = 0 ] && echo "VCM CHECK: PASS" || echo "VCM CHECK: FAIL"; exit $rc
