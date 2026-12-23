"""tile_pex_raw.spice -> tile_pex.spice: nodes that only carry capacitors (isolated metal fragments, no DC path) get a 1 Tohm resistor to gnd so that ngspice finds an operating point."""
import re
raw = open('tile_pex_raw.spice').read().splitlines(); dev = set(); capn = set(); out = []
for l in raw:
    t = l.split()
    if not t or t[0].startswith('*'): continue
    if t[0][0] == 'X':
        nn = 2 if 'cap_mim' in l else 4
        dev |= set(t[1:1 + nn])
    elif t[0][0] == 'C': capn |= set(t[1:3])
    out.append(l)
fl = sorted(n for n in capn if n not in dev and n not in ('0', 'gnd', 'vdda'))
for i, n in enumerate(fl): out.append(f'Rfl{i} {n} gnd 1e12')
open('tile_pex.spice', 'w').write('\n'.join(out) + '\n'); print('floating nodes', len(fl), 'of', len(capn), 'cap nodes;', sum(1 for l in out if l[:1] == 'C'), 'capacitors')
