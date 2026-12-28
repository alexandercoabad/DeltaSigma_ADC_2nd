"""Checks topdef2: every instance pin used exactly once, every net has two or more pins (or a TOP pin), no unknown pins, no unconnected pins."""
import collections, sys, topdef2 as T
errs = []; used = collections.Counter()
for net, pins in T.NETS.items():
    for (i, p) in pins:
        used[(i, p)] += 1
        if i == 'TOP': continue
        if i not in T.INST: errs.append(f'unknown instance {i} on net {net}'); continue
        if p not in T.BLOCKS[T.INST[i]][0]: errs.append(f'pin {p} not on block {T.INST[i]} ({i}, net {net})')
    if len(pins) < 2: errs.append(f'net {net} has one pin: {pins}')
for i, b in T.INST.items():
    for p in T.BLOCKS[b][0]:
        if used[(i, p)] == 0: errs.append(f'unconnected: {i}.{p}')
for k, v in used.items():
    if v > 1: errs.append(f'pin used {v} times: {k}')
print('instances', len(T.INST), 'nets', len(T.NETS), 'pin connections', sum(used.values()))
for b in sorted(set(T.INST.values())): print('  %-13s x%-2d %s' % (b, sum(1 for v in T.INST.values() if v == b), T.BLOCKS[b][1][:90]))
print('errors:', len(errs)); [print(' ', e) for e in errs]
sys.exit(1 if errs else 0)
