"""Figures for paper/paper1_1v8.tex (the loop figure is also used in paper/paper2_3v3.tex) from the stored runs (repo-relative). Needs numpy, matplotlib."""
import os, sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'sim2'); OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OUT, '..', 'sim')); import diag_metrics as dm
plt.rcParams.update({'font.size': 7, 'axes.linewidth': 0.6, 'lines.linewidth': 0.9, 'figure.dpi': 200})
def spec(b, M=3):
    b = np.asarray(b, float); N = len(b); w = np.hanning(N+1)[:-1]; P = np.abs(np.fft.rfft((b-b.mean())*w))**2; P[0] = 0
    return P/P[M-3:M+4].sum(), N
def smooth(x, n=8):
    k = np.ones(n)/n; return np.convolve(x, k, mode='same')
fig, ax = plt.subplots(1, 3, figsize=(7.2, 2.15))
# (a) spectra, N = 8192, fclk 1.024 MHz: frequency axis in Hz
a = ax[0]; fclk = 1.024e6
cases = [('tt, no noise', os.path.join(R, 'noise', 'tt_nf0_bits.npy'), '#1b6ca8'), ('tt, kT/C noise (seed 1)', os.path.join(R, 'noise', 'tt_nf2_s1_bits.npy'), '#2a9d8f'),
         ('ss/125, comparator gain 300', os.path.join(R, 'actions', 'corner_ss_125_bits.npy'), '#c1121f')]
for lab, f, c in cases:
    if not os.path.exists(f): continue
    P, N = spec(np.load(f)); fr = np.arange(len(P))*fclk/N
    a.semilogx(fr[1:], 10*np.log10(smooth(P[1:], 6)+1e-20), color=c, label=lab)
a.axvline(2000, color='0.5', lw=0.5, ls='--'); a.text(2100, -20, 'band\nedge', fontsize=6, color='0.4')
a.set_xlim(50, fclk/2); a.set_ylim(-120, 0); a.set_xlabel('frequency (Hz)'); a.set_ylabel('dB rel. tone'); a.legend(fontsize=5.5, loc='lower right', frameon=False); a.set_title('(a) output spectra, N = 8192', fontsize=7)
# (b) HD vs vcm capacitor at 4x switches (N = 2048, tone 1.5 kHz)
b = ax[1]; caps = [0, 5, 10, 20, 50, 100]; h2 = []; h3 = []
for c in caps:
    f = os.path.join(R, 'actions', 'cvcm_%dpF_bits.npy' % c); m = dm.metrics(np.load(f), 3); h2.append(m['HD2']); h3.append(m['HD3'])
x = np.arange(len(caps)); b.plot(x, h2, 'o-', ms=3, color='#1b6ca8', label='HD2'); b.plot(x, h3, 's-', ms=3, color='#c1121f', label='HD3')
b.set_xticks(x); b.set_xticklabels([str(c) for c in caps]); b.set_xlabel('capacitor on vcm (pF)'); b.set_ylabel('dBc'); b.set_ylim(-95, -30); b.legend(fontsize=6, frameon=False); b.set_title('(b) vcm decoupling (4x switches)', fontsize=7)
# (c) HD3 vs switch width with and without the capacitor
c3 = ax[2]; ws = [1, 2, 4, 8]
with_cap = [dm.metrics(np.load(os.path.join(R, 'actions', 'width_x%d_bits.npy' % w)), 3) for w in ws]
d = os.path.join(R, 'diag'); wo = [dm.metrics(np.load(os.path.join(d, n + '_bits.npy')), 3) for n in ('tg1', 'base', 'tg4', 'tg8')]
c3.plot(range(4), [m['HD3'] for m in wo], 's-', ms=3, color='#c1121f', label='no vcm capacitor'); c3.plot(range(4), [m['HD3'] for m in with_cap], 'o-', ms=3, color='#2a9d8f', label='50 pF on vcm')
c3.set_xticks(range(4)); c3.set_xticklabels(['1x', '2x', '4x', '8x']); c3.set_xlabel('switch width (x 0.5/1.5 um)'); c3.set_ylabel('HD3 (dBc)'); c3.set_ylim(-95, -30); c3.legend(fontsize=6, frameon=False); c3.set_title('(c) switch width', fontsize=7)
for x_ in ax: x_.grid(alpha=0.25, lw=0.4)
plt.tight_layout(pad=0.4); plt.savefig(os.path.join(OUT, 'fig_loop_2nd.pdf')); plt.savefig(os.path.join(OUT, 'fig_loop_2nd.png'), dpi=200); print('ok')
