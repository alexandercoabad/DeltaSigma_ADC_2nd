"""Paper results figure for the TILE netlist (tt): (a) INL of the 17-point DC sweep, (b) spectrum of the -6 dBFS sine run, (c) SNDR versus level.
Inputs: results/inl_tile_pexp_tt_level_*.json (tb_tile_inl.py), ../pex/results/top_bits_pexp_tt_r1e10.txt, results/tilequality_lvl_*.json (tb_tile_quality.py),
../../top_compact/results/ideal_first_order_ref.json.  usage: plot_paper_fig_tile.py -> ../../../figures/paper_results.pdf  (prints the numbers quoted in the paper)"""
import os, glob, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = lambda f: os.path.join(H, 'results', f)
plt.rcParams.update({'font.size': 7, 'axes.titlesize': 7.5, 'legend.fontsize': 6, 'font.family': 'serif'})
fig, ax = plt.subplots(1, 4, figsize=(7.2, 2.4), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.05]))
d = sorted([json.load(open(f)) for f in glob.glob(R('inl_tile_pexp_tt_level_*.json'))], key=lambda r: r['k'])
x = np.array([r['vin'] for r in d]); code = 1024*np.array([r['ones_density'] for r in d]); b, a = np.polyfit(x, code, 1); inl = code - (a + b*x); res = 1024/d[0]['meas_cycles']
print('levels', len(d), 'max |INL| LSB10', round(float(np.abs(inl).max()), 2), 'end-point INL', round(float(inl[0]), 2), round(float(inl[-1]), 2), 'gain error %', round(100*(b*1.6/1024 - 1), 2), 'resolution', res)
ax[0].axhspan(-res/2, res/2, color='0.88', label=r'$\pm$1 LSB$_{10}$: sweep resolution'); ax[0].plot(x, inl, 'o-', ms=2.5, lw=.8, label='INL vs least-squares line')
ax[0].set(xlabel='DC input relative to vcm (V)', ylabel='INL (LSB$_{10}$)', title='(a) INL, %d DC levels' % len(d)); ax[0].set_ylim(-3, 3.6); ax[0].legend(loc='lower center', fontsize=5); ax[0].grid(alpha=.3)
F = 1.024e6
def spec(fn):
    xs = np.array([int(c) for c in open(os.path.join(H, '..', 'pex', 'results', fn)).read().strip() if c in '01'])*2.0-1; n = len(xs)
    X = np.abs(np.fft.rfft((xs-xs.mean())*np.hanning(n)))**2; k = np.argmax(X[2:int(5000*n/F)])+2; return np.fft.rfftfreq(n, 1/F)/1e3, X/X[k-1:k+2].sum()
for fn, lab, c in (('top_bits_pexp_tt_r1e10.txt', 'with junction areas, 56.1 dB', 'C0'), ('top_bits_pexn_tt_v2_r1e10_gear.txt', 'without, 57.7 dB (Gear)', 'C1')):
    f, X = spec(fn); ax[1].semilogx(f[1:], 10*np.log10(np.maximum(X[1:], 1e-30)), lw=.5, color=c, alpha=.85, label=lab)
ax[1].axvline(4, color='k', ls='--', lw=.6); ax[1].set(xlabel='frequency (kHz)', ylabel='dB rel. tone', title='(b) spectra, N = 4096', ylim=(-110, 5)); ax[1].grid(alpha=.3); ax[1].legend(loc='upper left', fontsize=5.5)
ref = json.load(open(os.path.join(H, '..', '..', 'top_compact', 'results', 'ideal_first_order_ref.json'))); lv = sorted(int(k) for k in ref); pts = [(-6, 56.06)]  # -6 dBFS: tile, 10 GOhm leak (top_sndr_pexp_tt_r1e10.json); the other levels: tile, no resistor, Gear solver (../pex/results/tilequality_lvl_*.json)
for case, dB in (('lvl_m40', -40), ('lvl_m20', -20), ('lvl_m3', -3)):
    fn = os.path.join(H, '..', 'pex', 'results', f'tilequality_{case}.json')
    if os.path.exists(fn): pts.append((dB, json.load(open(fn))['sndr_dB']))
pts.sort(); print('level points', pts)
ax[2].fill_between(lv, [ref[str(l)]['sndr_min'] for l in lv], [ref[str(l)]['sndr_max'] for l in lv], color='0.85', label='ideal 1st-order, 12 runs'); ax[2].plot(lv, [ref[str(l)]['sndr_median'] for l in lv], 'k--', lw=.7, label='ideal, median')
ax[2].plot(*zip(*pts), 'o-', ms=3.5, lw=.8, label='extracted tile (1 run each)'); ax[2].set(xlabel='input level (dBFS)', ylabel='SNDR, 4 kHz band (dB)', title='(c) SNDR vs level'); ax[2].legend(loc='upper left'); ax[2].grid(alpha=.3)

# (d) all tile single runs against the spread of an ideal first-order loop (tools/mc_ideal.py, same analysis, random start state)
ns = {'np': np}; exec(open(os.path.join(H, '..', '..', '..', 'tools', 'mc_ideal.py')).read().split("rng=np.random.default_rng(1)")[0], ns)
rng = np.random.default_rng(1); ideal = np.array([ns['run'](rng.uniform(-1, 1), 0, 0, rng) for _ in range(300)]); p5, p95 = np.percentile(ideal, [5, 95])
runs = [('pexp', 56.06), ('pexn', 57.66), ('2.25 kHz', 56.96), ('2.75 kHz', 62.55), ('no R, Gear', 56.13), ('rcsn', 54.72), ('rcs', 51.41), ('rcs0', 49.66), ('SS', 51.15), ('FF', 57.99)]  # rcs, rcsn, rcs0: wire-R netlists (SPREAD.md)
ax[3].axhspan(p5, p95, color='0.85', label='ideal loop 5-95 %'); ax[3].axhline(np.median(ideal), color='k', ls='--', lw=.6)
for i, (l, v) in enumerate(runs): ax[3].plot(i, v, 'o', ms=3, color='C0' if i < 5 else ('C3' if i < 8 else 'C2'))
ax[3].set_xticks(range(len(runs))); ax[3].set_xticklabels([r[0] for r in runs], rotation=90, ha='center', fontsize=5.5); ax[3].set(ylabel='SNDR (dB)', title='(d) tile single runs', ylim=(43, 64)); ax[3].grid(alpha=.3); ax[3].legend(loc='lower left', fontsize=5)
print('ideal loop mean %.1f sd %.1f p5 %.1f p95 %.1f' % (ideal.mean(), ideal.std(), p5, p95))
fig.tight_layout(pad=0.4, w_pad=0.8); out = os.path.join(H, '..', '..', '..', 'figures', 'paper_results.pdf'); fig.savefig(out); print(out)
