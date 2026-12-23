#!/usr/bin/env bash
# Cs / Ci capacitor array (MIM, supply independent): build, Magic + KLayout DRC, LVS with 4 negative tests, extracted Cs and Ci at TT against design/params.json (1 %), Cs/Ci ratio at all seven corners.
# Prints "MIM CHECK: PASS" only if all is clean.
cd "$(dirname "$0")"; rc=0
bash build.sh > build.out 2>&1 || { cat build.out; echo "MIM CHECK: FAIL (build)"; exit 1; }
n=$(grep -h "DRC_COUNT" build/drc_cap.log | sed 's/.*DRC_COUNT: *//'); [ -z "$n" ] && echo "Magic DRC: clean" || { echo "Magic DRC: $n"; rc=1; }
bash lvs.sh || rc=1
k=$(bash drc.sh | sed 's/.*: //'); echo "KLayout DRC items: $k"; [ "$k" = 0 ] || rc=1
python3 cap_values.py | tee cap_values.txt
python3 - <<'P' || rc=1
import json, sys
p = json.load(open('../../design/params.json'))['caps']; rows = [l.split() for l in open('cap_values.txt') if l.split()[:1] and l.split()[0] in ('tt', 'll', 'hh', 'ss', 'ff', 'hl', 'lh')]
tt = [r for r in rows if r[0] == 'tt'][0]; cs, ci = float(tt[1]) * 1e-12, float(tt[2]) * 1e-12; ok = True
for nm, got, want in (('Cs', cs, p['cs_F']), ('Ci', ci, p['ci_F'])):
    e = abs(got / want - 1) * 100; print('%s TT %.4f pF vs params %.4f pF (%.2f %%)' % (nm, got * 1e12, want * 1e12, e)); ok &= e < 1
r = max(abs(float(x[3]) - cs / ci * 0 - p['cs_F'] / p['ci_F']) for x in rows); print('largest Cs/Ci deviation from %.3f over %d corners: %.5f' % (p['cs_F'] / p['ci_F'], len(rows), r)); ok &= r < 1e-3
sys.exit(0 if ok else 1)
P
rm -f build.out klayout.log; [ $rc = 0 ] && echo "MIM CHECK: PASS" || echo "MIM CHECK: FAIL"; exit $rc
