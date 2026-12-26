"""Generate the Cs/Ci capacitor array (Magic .mag) from unit MIM capacitors.  Units: 1 = 5 nm.
3 columns x 2 rows of identical unit caps (columns Ci | Cs | Ci): Cs = the 2 middle units, Ci = the 4 outer units, so both have the same centroid and the
ratio is a unit count.  Top plates (metal4 over the capm): the four Ci units = g (OTA input, virtual ground), the two Cs units = cs_t (switched between vcm and g); bottom plates (metal3) = cs_b (middle), ci_b (outer)."""
import os, re, glob
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')
unit = [os.path.basename(f)[:-4] for f in glob.glob(f'{B}/sky130_fd_pr__cap_mim_m3_1_*.mag')]
unit = [u for u in unit if 'FIXED' not in u]
# the unit cell is the one with w=22.2 (the warm-up cell is 5 x 5)
for u in unit:
    if 'w 22.2 l 22.2' in open(f'{B}/{u}.mag').read(): U = u
PX, PY = 5200, 5400          # pitch 26 x 27 um: capm.11 needs capm 1.34 um from the neighbour's metal3
R, LAB, uses = [], [], ''
def rect(l, x1, y1, x2, y2): R.append((l, int(x1), int(y1), int(x2), int(y2)))
NC, NR = int(os.environ.get('NC', 5)), int(os.environ.get('NR', 10))      # 5 x 10 = 50 units of 1 pF
cols = list(range(NC)); rows = list(range(NR))
for c in cols:
    for r in rows:
        uses += f"use {U}  c{c}r{r}\ntimestamp 0\ntransform 1 0 {c*PX} 0 1 {r*PY}\nbox -2436 -2260 2436 2260\n"
fx = lambda c: c*PX + 2384            # bottom-plate (via3 column) x of column c
W = 60
YL = -3000                            # vcm lane (top plates) below row 0
YT = (NR-1)*PY + 2260 + 640           # gnd lane (bottom plates) above the last row
for c in cols:
    x = c*PX - 800
    rect('metal4', x-W, YL-100, x+W, (NR-1)*PY+2000)        # top plates of the whole column + stub down to the vcm lane
rect('metal4', 0-800-W, YL-100, (NC-1)*PX-800+W, YL+100); LAB.append(('metal4', (NC-1)*PX-800, YL, 'vcm'))
for c in cols:
    rect('metal4', fx(c)-40, -2248, fx(c)+40, YT+100)         # bottom plates of the whole column (m3 via3 contacts) up to the gnd lane
rect('metal4', fx(0)-40, YT-100, fx(NC-1)+40, YT+100); LAB.append(('metal4', fx(NC-1), YT, 'gnd'))
out = ['magic', 'tech sky130A', 'magscale 1 2', 'timestamp 0', '<< checkpaint >>', 'rect -2000 -2000 2000 2000']
by = {}
for l, a, b, c, d in R: by.setdefault(l, []).append((a, b, c, d))
for l, rs in by.items(): out.append(f'<< {l} >>'); out += [f'rect {a} {b} {c} {d}' for a, b, c, d in rs]
out.append('<< labels >>')
for i, (l, x, y, t) in enumerate(LAB):
    out.append(f'flabel {l} {x} {y} {x} {y} 0 FreeSans 120 0 0 0 {t}'); out.append(f'port {i+1} nsew')
out.append('<< end >>')
head, rest = ('\n'.join(out) + '\n').split('<< checkpaint >>', 1)
open(f'{B}/cap_array.mag', 'w').write(head + uses + '<< checkpaint >>' + rest)
print('unit', U)
