"""Capacitor array of one side of the 2nd-order loop, caps set E, built from identical unit MIM capacitors (cap_mim_m3_1 w = l = UW um, 4 columns x ... see COLS).
Units: 1 = 5 nm (magscale 1 2).  Unit cell facts (read from the PDK pcell, w = l = 7.85 as an example): metal3 plate (bottom) x -1001..1001, y -825..825; capm x -961..609; top plate = metal4 over the capm contact, x -922..570, y -746..745;
bottom plate = via3 column at x 917..981 with a metal4 strip x 901..997, y -813..813.
Each column = one capacitor (or part of one), ROWS units stacked: the top plates of a column merge into one vertical metal4 bar, the bottom-plate strips into another; the columns of one capacitor are joined by a metal4 lane (no metal5, no via4: not allowed in Tiny Tapeout) above (top plates) and below (bottom plates).
Capacitor -> columns: cs1 7 units (2 columns, 8 slots, one left empty), ci1 20 units (5 columns), cs2 4 units (1 column), ci2 8 units (2 columns).  NOT common centroid; the empty slot is not filled with a dummy (both are listed as open items)."""
import os, sys, re, glob
UW = float(os.environ.get('UW', '7.7')); ROWS = int(os.environ.get('ROWS', '4')); OUT = os.environ.get('OUT', 'cap_side')
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')
unit = None
for f in glob.glob(f'{B}/sky130_fd_pr__cap_mim_m3_1_*.mag'):
    t = open(f).read()
    if f'w {UW:g} l {UW:g}' in t and 'FIXED' not in os.path.basename(f): unit = os.path.basename(f)[:-4]; U = t
assert unit, 'unit cell not generated'
BB = list(map(int, re.search(r'string FIXED_BBOX (.*)', U).group(1).split()))
# geometry of the unit read from the generated cell
def rects(layer):
    m = re.search(r'<< %s >>\n(.*?)(?=<<)' % layer, U, re.S); return [tuple(map(int, l.split()[1:])) for l in m.group(1).strip().splitlines()]
m3 = rects('metal3'); m4 = rects('metal4'); cap = rects('mimcap')
x3 = (min(r[0] for r in m3), max(r[2] for r in m3)); y3 = (min(r[1] for r in m3), max(r[3] for r in m3))
via3 = rects('via3')[0]
# top plate m4: the big rect; bottom strip: the tall rect at the via3 column
topr = [r for r in m4 if (r[2]-r[0]) > 400 and (r[3]-r[1]) < 2*abs(y3[0])][0]
_b = [r for r in m4 if r[0] >= via3[0]-20]
botr = (min(r[0] for r in _b), min(r[1] for r in _b), max(r[2] for r in _b), max(r[3] for r in _b))   # the unit draws a 0.08 um ring there: fill it
topr = (min(r[0] for r in m4 if r[1] <= -400 and r[3] >= 400 and r[0] < 0), topr[1], max(r[2] for r in m4 if r[0] < 0), topr[3])
# plain numbers for the pitch
PX = (x3[1]-x3[0]) + 232; PY = (y3[1]-y3[0]) + 232   # capm.11: capm 1.34 um from a neighbour's metal3; the capm is inset 0.2 um from its own metal3 on the left and top/bottom
cap_h = max(r[3] for r in cap)-min(r[1] for r in cap); cap_w = max(r[2] for r in cap)-min(r[0] for r in cap)
PY = max(PY, cap_h + 268 + 2)          # capm spacing 1.34 um
PX = max(PX, cap_w + 268 + 2)
GROUPS = [('cs1', 7, 2), ('ci1', 20, 5), ('cs2', 4, 1), ('ci2', 8, 2)]   # name, units, columns
if os.environ.get('GRP'): GROUPS = [(g.split(',')[0], int(g.split(',')[1]), int(g.split(',')[2])) for g in os.environ['GRP'].split(';')]
NAMES = {'cs1': ('cs1_t', 'cs1_b'), 'ci1': ('ci1_g', 'ci1_o'), 'cs2': ('cs2_t', 'cs2_b'), 'ci2': ('ci2_g', 'ci2_o'), 'vcm': ('vcm', 'gnd')}
R, LAB, uses = [], [], ''
def rect(l, x1, y1, x2, y2): R.append((l, int(x1), int(y1), int(x2), int(y2)))
col = 0; cols = {}; nunits = 0
for name, n, nc in GROUPS:
    cols[name] = []
    left = n
    for k in range(nc):
        cnt = min(ROWS, left); left -= cnt
        cols[name].append((col, cnt)); col += 1
NC = col
W4 = 120; W5 = 160   # no via4 and no metal5: Tiny Tapeout does not allow metal 5 (29 Dec), the lanes are metal4
yt = (ROWS-1)*PY + topr[3] + 700           # top lane centre (metal4, 1.6 um wide; was metal5)
yb = botr[1] - 700                          # bottom lane centre
for name, n, nc in GROUPS:
    for (c, cnt) in cols[name]:
        x0 = c*PX
        for r in range(cnt):
            uses += f"use {unit}  u_{name}_{c}_{r}\ntimestamp 0\ntransform 1 0 {x0} 0 1 {r*PY}\nbox {BB[0]} {BB[1]} {BB[2]} {BB[3]}\n"
            nunits += 1
        # top-plate bar (metal4): from the first to the last unit of the column, extended to a pad under the top lane
        xtc = x0 + (topr[0]+topr[2])//2
        rect('metal4', x0+topr[0], topr[1], x0+topr[2], (cnt-1)*PY + topr[3])
        # bottom-plate bar
        rect('metal4', x0+botr[0], botr[1], x0+botr[2], (cnt-1)*PY + botr[3])
        xbc = x0 + (botr[0]+botr[2])//2
        # via to the lanes: tops go to the top lane at yt, bottoms to the bottom lane at yb; the bars of columns with fewer than ROWS units are extended up to the lane
        ytop_bar = (cnt-1)*PY + topr[3]
        # top lane via pad
        rect('metal4', xtc-W4, yt-W4, xtc+W4, yt+W4)
        rect('metal4', x0+topr[0], ytop_bar-1, x0+topr[2], yt+W4) if False else rect('metal4', xtc-60, ytop_bar-2, xtc+60, yt+W4)
        # bottom lane via pad: the bar is 0.48 um wide; widen it near the lane
        rect('metal4', xbc-W4, yb-W4, xbc+W4, yb+W4)
        rect('metal4', xbc-48, yb-W4, xbc+48, botr[1]+2)
    # lanes: one metal4 stripe per capacitor on top and bottom
    c0, c1 = cols[name][0][0], cols[name][-1][0]
    xa = c0*PX + (topr[0]+topr[2])//2; xz = c1*PX + (topr[0]+topr[2])//2
    xz = max(xz, xa+260)
    rect('metal4', xa-W5, yt-W5, xz+W5, yt+W5); LAB.append(('metal4', xa, yt, NAMES[name][0]))
    xa = c0*PX + (botr[0]+botr[2])//2; xz = c1*PX + (botr[0]+botr[2])//2
    xz = max(xz, xa+260)
    rect('metal4', xa-W5, yb-W5, xz+W5, yb+W5); LAB.append(('metal4', xa, yb, NAMES[name][1]))
out = ['magic', 'tech sky130A', 'magscale 1 2', 'timestamp 0']
by = {}
for l, a, b, c, d in R: by.setdefault(l, []).append((a, b, c, d))
head = '\n'.join(out) + '\n'
body = ''
for l, rs in by.items(): body += f'<< {l} >>\n' + ''.join(f'rect {a} {b} {c} {d}\n' for a, b, c, d in rs)
body += '<< labels >>\n'
for i, (l, x, y, t) in enumerate(LAB): body += f'flabel {l} {x} {y} {x} {y} 0 FreeSans 120 0 0 0 {t}\nport {i+1} nsew\n'
body += '<< end >>\n'
# the 'use' lines must come before the layers in a .mag file after a checkpaint; write as the original generator does
open(f'{B}/{OUT}.mag', 'w').write(head + uses + body)
print('unit', unit, 'units', nunits, 'columns', NC, 'pitch um %.2f x %.2f' % (PX/200, PY/200), 'unit pF target', UW)
