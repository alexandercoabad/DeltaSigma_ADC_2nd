"""Figures of paper/paper2_3v3.tex. usage: python3 make_figs_v33p.py V33P_RAWDIR V33I_RAWDIR OUTDIR
 fig_tile_sine.pdf : (a) bit stream over one input period with the input, (b) CIC3 output codes (stems) with the ideal code
 fig_tile_inl.pdf  : (a) INL from 17 DC levels, (b) spectra with and without the extracted C, (c) SNDR against level, (d) SNDR of the 18 runs
Data: dsm2-v33p (sine, 8192 clocks) and dsm2-v33i (DC sweep, level sweep; optional). Needs numpy, matplotlib."""
import sys, os, glob, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
SKIP = 128   # run_dsm2_fd.py discards 128 start-up clocks: bit i is clock SKIP+i
R = 256; ORD = 3; FCLK = 1.024e6; T = 1/FCLK; VREF = 0.3
raw, rawi, out = sys.argv[1], sys.argv[2], sys.argv[3]
def cic(bits, phase=0, outw=16):
    d = (np.asarray(bits) > 0).astype(np.int64); h = np.ones(1, dtype=np.int64)
    for _ in range(ORD): h = np.convolve(h, np.ones(R, dtype=np.int64))
    y = np.convolve(d, h)[:len(d)]; w = y[phase::R]; return np.minimum(w >> (ORD*8 - outw), (1 << outw) - 1)
def spec(b, M=5):
    b = np.asarray(b, float); N = len(b); w = np.hanning(N+1)[:-1]; P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0
    return P/P[M-1:M+2].sum()
def sj(prefix): return json.load(open(prefix + '.json'))['SNDR_dB']      # SNDR of the run itself (strict in-band), as in the summary tables
def strict(b, M=5, osr=256):
    b = np.asarray(b, float); N = len(b); w = np.hanning(N+1)[:-1]; nb = N//(2*osr); P = np.abs(np.fft.rfft((b-(b*w).sum()/w.sum())*w))**2; P[0] = 0
    ks = [k for k in range(1, nb+1) if not (M-1 <= k <= M+1)]; return 10*np.log10(P[M-1:M+2].sum()/P[ks].sum())
plt.rcParams.update({'font.size': 7, 'axes.linewidth': 0.6, 'lines.linewidth': 0.9, 'figure.dpi': 200})
BL, RD, GR = '#1f77b4', '#d62728', '#2ca02c'
# ---- fig 1 (full width): (a) 2 kHz sine, -6 dBFS: the resolved bit stream and the input; (b) CIC3 codes of the 625 Hz run; (c) SNDR against the band edge
rs = os.environ.get('V33S', ''); 
import matplotlib.gridspec as gs
fig = plt.figure(figsize=(7.2, 3.3)); G = gs.GridSpec(2, 2, height_ratios=[1.15, 1], hspace=0.55, wspace=0.28)
a = fig.add_subplot(G[0, :]); bs = np.load(f'{rs}/v33s_tt27_B0_bits.npy').astype(float); Ms, Ns = 16, len(bs); ps = Ns/Ms       # 512 clocks per period
i0 = int(round(ps - SKIP)); n = int(round(ps)); tt = (np.arange(i0, i0+n) + SKIP - ps)*T*1e3
a.step(tt, bs[i0:i0+n], where='post', color='#1a2f9e', lw=0.6, label='output bitstream ($q$)')
tc = np.linspace(0, n*T*1e3, 600); a.plot(tc, 0.15/VREF*np.sin(2*np.pi*tc/(ps*T*1e3)), color=RD, lw=2.0, label='input sine (ideal source, normalised to full scale)')
a.set_xlim(0, n*T*1e3); a.set_ylim(-1.05, 1.05); a.set_xlabel('time (ms)'); a.set_ylabel('normalised to full scale'); a.set_title('Input sine and output bitstream, TT/27 $^\\circ$C, 3.3 V, 2 kHz, $-$6 dBFS, 512 clocks per period (extracted capacitances)', fontsize=7)
a.legend(fontsize=6, loc='upper right', frameon=True, framealpha=0.95); a.text(0.005, 0.9, '(a)', transform=a.transAxes, fontweight='bold', fontsize=8, bbox=dict(fc='white', ec='none', pad=1))
b = np.load(f'{raw}/v33p_tt27_s1_p1_bits.npy'); N = len(b); M = 5
a = fig.add_subplot(G[1, 0]); code = cic(b, 0); m = np.arange(len(code)); fo = M/(N*T)*R*T
A = np.c_[np.sin(2*np.pi*fo*m), np.cos(2*np.pi*fo*m), np.ones(len(m))][3:]; cf, *_ = np.linalg.lstsq(A, code[3:].astype(float), rcond=None)
mm = np.linspace(3, len(code)-1, 600); a.plot(mm*R*T*1e3, cf[0]*np.sin(2*np.pi*fo*mm)+cf[1]*np.cos(2*np.pi*fo*mm)+cf[2], color=RD, lw=0.7, label='sine fit')
a.step(m[3:]*R*T*1e3, code[3:], where='post', color=BL, lw=0.5, alpha=0.6, label='held code')
a.vlines(m[3:]*R*T*1e3, 2**15, code[3:], color=GR, lw=0.9); a.plot(m[3:]*R*T*1e3, code[3:], 'o', ms=2.5, color=GR, label='CIC3 code (stems)')
a.set_xlabel('time (ms), 625 Hz tone, 0.25 V per side'); a.set_ylabel('16-bit code'); a.legend(fontsize=5.5, frameon=False, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=3, borderaxespad=0.2, handlelength=1.5, columnspacing=1.0); a.text(0.01, 0.03, '(b)', transform=a.transAxes, fontweight='bold', fontsize=8)
a = fig.add_subplot(G[1, 1]); edges = (2000, 3400, 4000, 6000, 8000)
def sb(bb, Mt, fb):
    bb = np.asarray(bb, float); Nn = len(bb); w = np.hanning(Nn+1)[:-1]; Pp = np.abs(np.fft.rfft((bb-(bb*w).sum()/w.sum())*w))**2; Pp[0] = 0
    nb = int(round(fb/(FCLK/Nn))); ks = [k for k in range(1, nb+1) if not (Mt-1 <= k <= Mt+1)]; return 10*np.log10(Pp[Mt-1:Mt+2].sum()/Pp[ks].sum())
for k_, lab, c in (('ssm40', 'SS/-40', BL), ('tt27', 'TT/27', GR), ('tt125', 'TT/125', RD)):
    a.plot(np.array(edges)/1e3, [np.mean([sb(np.load(f'{raw}/v33p_{k_}_s{s}_p1_bits.npy'), 5, e) for s in (1, 2)]) for e in edges], 'o-', ms=2.5, color=c, label=lab)
    f3 = glob.glob(f'{rs}/../v33t_in/v33t_{k_}_*_bits.npy') + glob.glob(f'{rs}/v33t_{k_}_*_bits.npy')
    for f in f3:
        if '_T3' in f: continue
        a.plot([4], [sb(np.load(f), 24, 4000)], '*', ms=6, color=c)
a.plot([], [], '*', color='0.3', ms=6, label='3 kHz tone'); a.axhline(74, color='0.4', lw=0.6, ls='--'); a.text(2.0, 74.6, '74 dB', fontsize=5.5, color='0.3')
a.set_xlabel('band edge (kHz)'); a.set_ylabel('SNDR (dB)'); a.legend(fontsize=5.5, frameon=False, ncol=2, loc='lower center', bbox_to_anchor=(0.5, 1.0), borderaxespad=0.2); a.text(0.01, 0.03, '(c)', transform=a.transAxes, fontweight='bold', fontsize=8); a.set_xlim(1.5, 8.5); a.set_ylim(68, 92)
for x_ in fig.axes: x_.grid(alpha=0.25, lw=0.4)
fig.subplots_adjust(left=0.08, right=0.99, top=0.95, bottom=0.1); plt.savefig(f'{out}/fig_tile_sine.pdf'); plt.savefig(f'{out}/fig_tile_sine.png', dpi=200)
# ---- fig 2: panels (a) INL and (c) level sweep only if dsm2-v33i data exist
C = [('ssm40', 'SS/-40', BL), ('tt27', 'TT/27', GR), ('tt125', 'TT/125', RD)]
inl = {}
for k_, lab, c in C:
    pts = []
    for f in sorted(glob.glob(f'{rawi}/v33i_{k_}_L*_bits.npy')):
        j = json.load(open(f.replace('_bits.npy', '.json'))); co = cic(np.load(f), 0).astype(float)[4:]; pts.append((j['vin_amp'], co.mean()/2**16))
    if len(pts) >= 5:
        x, y = np.array(sorted(pts)).T; p = np.polyfit(x, y, 1); inl[k_] = (x, (y - np.polyval(p, x))*2**12)
lv = []
for f in sorted(glob.glob(f'{rawi}/v33i_tt27_A*_bits.npy')):
    j = json.load(open(f.replace('_bits.npy', '.json'))); lv.append((20*np.log10(j['vin_amp']/VREF), j['SNDR_dB']))
names = (['inl'] if inl else []) + ['spec'] + (['lev'] if len(lv) >= 3 else []) + ['runs']
fig, axs = plt.subplots(1, len(names), figsize=(1.8*len(names), 1.65)); ax = dict(zip(names, np.atleast_1d(axs))); L = {n: '(%s)' % 'abcd'[i] for i, n in enumerate(names)}
if inl:
    a = ax['inl']; a.set_title(L['inl'] + ' INL, DC levels', fontsize=7); a.set_xlabel('DC input per side (V)'); a.set_ylabel('INL (12-bit LSB)'); a.axhspan(-1, 1, color='0.85', zorder=0, label='$\\pm$1 LSB')
    for k_, lab, c in C:
        if k_ in inl: a.plot(*inl[k_], 'o-', ms=2.2, color=c, label=lab)
    a.legend(fontsize=5.5, frameon=False)
a = ax['spec']; a.set_title(L['spec'] + ' spectra, TT/27', fontsize=7)
for case, lab, c in ((0, 'control', BL), (1, 'extracted C', RD)):
    bb = np.load(f'{raw}/v33p_tt27_s1_p{case}_bits.npy'); P = spec(bb); fr = np.arange(len(P))*FCLK/len(bb)
    a.semilogx(fr[1:], 10*np.log10(np.convolve(P[1:], np.ones(4)/4, 'same') + 1e-20), color=c, lw=0.7, label=f'{lab}, {sj(f"{raw}/v33p_tt27_s1_p{case}"):.1f} dB')
a.axvline(2000, color='0.5', lw=0.5, ls='--'); a.set_xlim(100, FCLK/2); a.set_ylim(-130, 0); a.set_xlabel('frequency (Hz)'); a.set_ylabel('dB rel. tone'); a.legend(fontsize=5.5, frameon=False, loc='upper right')
if 'lev' in ax:
    a = ax['lev']; a.set_title(L['lev'] + ' SNDR against level', fontsize=7); a.set_xlabel('input level (dBFS of $V_{ref}$)'); a.set_ylabel('SNDR, 2 kHz band (dB)')
    x, y = np.array(sorted(lv)).T; a.plot(x, y, 'o-', ms=2.5, color=GR, label='extracted C, TT/27'); a.plot(x, y[-1] + (x - x[-1]), '--', color='0.5', lw=0.6, label='slope 1'); a.legend(fontsize=5.5, frameon=False)
a = ax['runs']; a.set_title(L['runs'] + ' 18 runs, in-band', fontsize=7); a.set_ylabel('SNDR (dB)'); a.axhline(74, color='0.4', lw=0.6, ls='--'); a.text(0.3, 74.4, '74 dB', fontsize=5.5, color='0.3')
x0 = 0
for k_, lab, c in C:
    for s in (1, 2):
        for p, mk in ((0, 'o'), (1, 's'), (2, '^')):
            a.plot(x0 + p*0.25, sj(f'{raw}/v33p_{k_}_s{s}_p{p}'), mk, ms=3, color=c, mfc='none' if p == 0 else c)
        x0 += 1
a.set_xticks([0.25 + i for i in range(6)]); a.set_xticklabels(['SS\ns1', 'SS\ns2', 'T27\ns1', 'T27\ns2', 'T125\ns1', 'T125\ns2'], fontsize=5.5); a.set_ylim(70, 92)
a.plot([], [], 'o', mfc='none', color='0.3', ms=3, label='control'); a.plot([], [], 's', color='0.3', ms=3, label='extracted C'); a.plot([], [], '^', color='0.3', ms=3, label='no MIM pairs'); a.legend(fontsize=5, frameon=False, loc='upper right')
for x_ in ax.values(): x_.grid(alpha=0.25, lw=0.4)
plt.tight_layout(pad=0.4); plt.savefig(f'{out}/fig_tile_inl.pdf'); plt.savefig(f'{out}/fig_tile_inl.png', dpi=200); print('ok', names)
