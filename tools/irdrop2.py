"""IR drop and current density in the flat power nets (met1..met4, vias; decimator macro met4 only).  usage: python3 -I irdrop2.py nets.pkl pins.csv [scale] [feed: both|bottom]"""
import sys, csv, pickle, numpy as np
from PIL import Image, ImageDraw
import scipy.sparse as sp, scipy.sparse.linalg as sla
from collections import defaultdict
nets = pickle.load(open(sys.argv[1], 'rb')); pinsf = sys.argv[2]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
FEED = sys.argv[4] if len(sys.argv) > 4 else 'both'; THR = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
P = 0.085; W, H = 319.24, 225.76; nx, ny = int(W/P)+1, int(H/P)+1
RS = {'met1': 0.125, 'met2': 0.125, 'met3': 0.047, 'met4': 0.047}
RV = {'via': 4.5, 'via2': 3.41, 'via3': 3.41}; CUT = {'via': .15**2, 'via2': .2**2, 'via3': .2**2}
LAY = ['met1', 'met2', 'met3', 'met4']; BET = {'via': ('met1', 'met2'), 'via2': ('met2', 'met3'), 'via3': ('met3', 'met4')}
STR = {'gnd': (296, 298), 'vddl': (302, 304), 'vdda': (308, 310)}
# worst-case DC currents, A (docs/V33_SCREEN.md: 2.0 mA total analog at ff/125 3.63 V; OTA 0.4 mA x4, replica 0.1, CMFB 0.05 x4, comparator 0.05, up/lvd 0.01 each; decimator 0.3 mA at 1.8 V)
IC = {'ota': 0.40e-3, 'vrep': 0.10e-3, 'cmfb': 0.05e-3, 'cmp': 0.05e-3, 'up': 0.01e-3, 'lvd': 0.01e-3, 'tg': 0.0, 'mc': 0.0, 'dec': 0.30e-3}
def cur(net, blk):
    if blk in ('dec', 'lvd', 'up'): return IC[blk] if net in ('vddl', 'gnd') else 0.0
    return 0.0 if net == 'vddl' else IC.get(blk, 0.0)
def ras(polys):
    im = Image.new('1', (nx, ny), 0); d = ImageDraw.Draw(im)
    for pg in polys: d.polygon([(x/1000/P, y/1000/P) for x, y in pg], fill=1)
    return np.array(im, bool)
pins = [r for r in csv.DictReader(open(pinsf)) if r['net'] in STR and r['inst'] != 'TOP']
for net in ('vdda', 'vddl', 'gnd'):
    N_ = nets[net]; mk = {k: ras(N_[k]) for k in LAY}; vm = {k: ras(N_[k]) for k in RV}
    idx = {}; n = 0
    for k in LAY:
        a = np.full((ny, nx), -1, np.int64); m = mk[k]; a[m] = np.arange(n, n+m.sum()); n += int(m.sum()); idx[k] = a
    rr = []; cc = []; gg = []
    for k in LAY:
        a = idx[k]; g = 1/RS[k]
        for s1, s2 in ((a[:, :-1], a[:, 1:]), (a[:-1, :], a[1:, :])):
            ok = (s1 >= 0) & (s2 >= 0); rr.append(s1[ok]); cc.append(s2[ok]); gg.append(np.full(ok.sum(), g))
    for v, (lo, hi) in BET.items():
        ok = vm[v] & (idx[lo] >= 0) & (idx[hi] >= 0); rr.append(idx[lo][ok]); cc.append(idx[hi][ok]); gg.append(np.full(ok.sum(), (P*P/CUT[v])/RV[v]))
    r = np.concatenate(rr); c = np.concatenate(cc); g = np.concatenate(gg)
    G = sp.coo_matrix((np.r_[g, g], (np.r_[r, c], np.r_[c, r])), shape=(n, n)).tocsr()
    L = (sp.diags(np.asarray(G.sum(1)).ravel()) - G).tocsr()
    # components: keep the one holding the stripe
    from scipy.sparse.csgraph import connected_components
    nc, lab = connected_components(G, directed=False)
    x1, x2 = STR[net]; iy, ix = int(100/P), int((x1+x2)/2/P); comp = lab[idx['met4'][iy, ix]]
    print(f'== {net}: {n} nodes, {int((lab==comp).sum())} in the stripe component, {nc} components')
    I = np.zeros(n); sinks = []; unatt = []
    ys, xs = {}, {}
    for k in LAY: ys[k], xs[k] = np.nonzero(idx[k] >= 0)
    by = defaultdict(list)
    for p in pins:
        if p['net'] == net: by[p['inst']].append(p)
    extra = []
    for inst, L_ in by.items():
        blk = L_[0]['block']; cI = cur(net, blk)*SC
        att = []
        for p in L_:
            iy, ix = int(round(float(p['y_um'])/P)), int(round(float(p['x_um'])/P)); best = None
            for k in LAY:
                d2 = (ys[k]-iy)**2 + (xs[k]-ix)**2
                if len(d2) == 0: continue
                j = d2.argmin()
                if best is None or d2[j] < best[0]: best = (d2[j], idx[k][ys[k][j], xs[k][j]])
            if best and best[0]*P*P <= 2.25 and lab[best[1]] == comp: att.append(best[1])
        att = list(dict.fromkeys(att))
        if not att: unatt.append((inst, blk, len(L_))); continue
        for a_, b_ in zip(att[:-1], att[1:]): extra.append((a_, b_))
        if cI: I[att[0]] += cI if net == 'gnd' else -cI; sinks.append((inst, blk, att[0], cI))
    if unatt: print('  not attached within 1.5 um (current ignored):', unatt)
    if extra:
        ea = np.array(extra); w = 1e3; m_ = len(ea)
        L = L + sp.coo_matrix((np.r_[np.full(m_, w), np.full(m_, w), np.full(m_, -w), np.full(m_, -w)], (np.r_[ea[:, 0], ea[:, 1], ea[:, 0], ea[:, 1]], np.r_[ea[:, 0], ea[:, 1], ea[:, 1], ea[:, 0]])), shape=(n, n)).tocsr()
    # feed: stripe ends
    fix = []
    yy, xx = ys['met4'], xs['met4']; sel = (xx*P >= x1) & (xx*P <= x2) & (lab[idx['met4'][yy, xx]] == comp)
    ends = ((yy*P < 8) | (yy*P > 218)) if FEED == 'both' else (yy*P < 8)
    fix = idx['met4'][yy[sel & ends], xx[sel & ends]]
    free = (lab == comp); free[fix] = False
    nodes = np.where(free)[0]; Lf = L[nodes][:, nodes].tocsc(); v = np.zeros(n); v[nodes] = sla.spsolve(Lf, I[nodes])
    print(f'  total {sum(s[3] for s in sinks)*1e3:.3f} mA; feed {FEED}; stripe pixels fixed {len(fix)}')
    rows = sorted(((abs(v[s[2]]), s) for s in sinks), key=lambda z: -z[0])
    for dv, s in rows[:12]: print(f'   {s[0]:8s} {s[1]:6s} {s[3]*1e3:5.3f} mA  drop {dv*1e3:6.2f} mV')
    # local current density per layer: node J = half the sum of |edge current| of its in-layer edges / pixel width, in mA/um
    for k in LAY:
        a = idx[k]; Jn = np.zeros(n)
        for s1, s2 in ((a[:, :-1], a[:, 1:]), (a[:-1, :], a[1:, :])):
            ok = (s1 >= 0) & (s2 >= 0); ie = np.abs(v[s1[ok]]-v[s2[ok]])/RS[k]
            np.add.at(Jn, s1[ok], ie/2); np.add.at(Jn, s2[ok], ie/2)
        sel = (a >= 0); vals = Jn[a[sel]]/P*1e3
        fixed = np.zeros(n, bool); fixed[fix] = True; vals = vals[~fixed[a[sel]]]
        j = vals.argmax() if len(vals) else 0
        print(f'   {k}: J max {vals.max():.2f} mA/um, p99.9 {np.percentile(vals, 99.9):.2f}, p99 {np.percentile(vals, 99):.2f}')
        from scipy import ndimage
        grid = np.zeros((ny, nx)); sl = (a >= 0); grid[sl] = Jn[a[sl]]/P*1e3
        lb, nl = ndimage.label(grid > THR, structure=np.ones((3, 3)))
        segs = []
        for i_, sl_ in enumerate(ndimage.find_objects(lb), 1):
            ys_, xs_ = sl_; ln = max(ys_.stop-ys_.start, xs_.stop-xs_.start)*P
            if ln >= 5: segs.append((round(ln, 1), round(xs_.start*P, 1), round(ys_.start*P, 1), round(xs_.stop*P, 1), round(ys_.stop*P, 1), round(float(grid[lb == i_].mean()), 2)))
        segs.sort(reverse=True); print(f'      {k}: {len(segs)} stretches >= 5 um with J > {THR} mA/um (len, x1,y1,x2,y2, mean J):', segs[:6])
