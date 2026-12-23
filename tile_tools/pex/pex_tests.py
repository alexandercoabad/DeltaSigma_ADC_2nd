#!/usr/bin/env python3
"""More tests on the extracted 1x2 tile (same netlist as run_sndr_pex.py: tile_pex.spice, capacitance only, schematic standard-cell clock generator, ideal vin/vrp/vrn).
usage: python3 pex_tests.py <case> [corner temp vdd]      (default tt 27 1.8; env NPTS = record length for smoke tests, default 4096; REPO, SKY130PR as in run_pex.sh)
cases (about 1.8 s per clock cycle on a hosted runner: a 4096-point run takes about 2 h, 'power' about 6 min):
  speech_<L>                 voice-band test: eight equal tones at bins 2 3 5 7 8 10 12 13 (500 to 3250 Hz), fixed random phases, total RMS L dB below a full-scale sine's RMS (L = 12 loud, 20 normal, 30 quiet speech; crest 7.7 dB). SNDR over 4 kHz and over 1 to 3.5 kHz by least-squares fit of the tones (speech_lib.py); distortion landing on a tone bin counts as signal
  twotone                    bins 7 and 9, 0.1 V each: tone levels, IM3 at bins 5/11, IM2 at bins 2/16
  ampsweep_<V>               bin 5, input amplitude V (0.025 0.05 0.1 0.283 0.35; 0.2 V is tt_5 of pex-1x2): SNDR, SFDR, HD2 (bin 10), HD3 (bin 15)
  level_<V>                  bin 7, amplitude V (0.283 0.04 0.004; 0.2 V is tt_7)
  inlhold_<i> | inldith_<i>  ONE DC level i (0..16) with a long hold (HOLD env, default 3072 clocks = 21 codes after the start-up codes, about 1.5 h): code mean, standard deviation and standard error. inldith adds a 5 mV peak dither at 0.1875 fclk (out of band, removed by the CIC2) that breaks up rational-density ripple. Merge with pex_merge.py (replaces the same level of the short sweep).
  inl_<i>                    DC levels i, i+6, i+12 of the 17-level sweep (+-0.39 V), 768 clocks each, through the CIC2 model; merge with pex_merge.py
  idle                       zero input: bit density and largest line below 10 kHz
  psrr                       50 mV supply ripple at bin 11, input 0.2 V at bin 7
  leak_<ohm>                 Rleak out-g = 1e12 / 1e14 ohm (1e10 is tt_7), bin 7
  fclk_<kHz>                 clock frequency 500 / 1500 / 2000 / 2500 kHz, bin 9 (the input frequency scales with the clock)
  sens_a<V> | sens_v<V>      bin 9 with input amplitude 0.1995 / 0.2005 or vref 0.3990 / 0.4010 (tt_9 = 0.2 V, 0.4 V): sensitivity of the tt_9 result
  power                      average supply current and power of the whole extracted loop incl. the clock generator, 192 clocks
Results: layout/tile1x2/pex/sim/ptest_<case>[_<corner>].json (+ _bits.npy for the FFT cases)."""
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.setdefault('REPO', os.path.abspath(os.path.join(H, '..', '..', '..')))
case = sys.argv[1]; cr = sys.argv[2:5] or ['tt', '27', '1.8']; corner, temp, vdd = cr[0], float(cr[1]), float(cr[2])
src = open(os.path.join(H, 'run_sndr_pex.py')).read().split("sys.argv[0] = REPO")[0]; sys.argv = ['x']
exec(src)                                                        # extracted netlist, clock generator and model overrides (defines netlist, dsm1.netlist = netlist)
sys.path[:0] = [REPO + '/model']
import numpy as np, run_dsm, analyze
OUT = os.path.join(H, 'sim'); os.makedirs(OUT, exist_ok=True)
N = int(os.environ.get('NPTS', 4096)); SKIP = 256; FC0 = 1.024e6
base = dsm1.netlist
def with_vin(expr):          # replace the input source line
    def f(**k):
        s = base(**k); l = [x for x in s.split('\n') if x.startswith('Bvin ')]; assert len(l) == 1
        return s.replace(l[0], 'Bvin vin 0 V = v(vcm) + ' + expr)
    return f
def sim(ncyc, **kw):
    for opt in (None, 'method=gear'):
        if opt: os.environ['SOLVEROPT'] = opt
        try: return run_dsm.run(ncyc=ncyc, corner=corner, temp=temp, vdd=vdd, **kw)
        except Exception as e: print('solver failed:', str(e)[:100], flush=True)
        finally: os.environ.pop('SOLVEROPT', None)
    raise RuntimeError('both solvers failed')
def dB(x): return float(20 * np.log10(x + 1e-30))
def spec(b):
    w = np.hanning(len(b)); P = np.abs(np.fft.rfft((b - b.mean()) * w)) ** 2; P[0] = 0
    return P, (lambda k, s=0: 2 * np.sqrt(P[max(k - s, 0):k + s + 1].sum() / (len(b) * np.sum(w ** 2))))
def save(res, bits=None, tag=None):
    name = 'ptest_%s%s' % (tag or case, '' if (corner, temp, vdd) == ('tt', 27, 1.8) else '_%s_%g_%g' % (corner, temp, vdd))
    res.update(case=case, corner=corner, temp=temp, vdd=vdd, N=N)
    json.dump(res, open(os.path.join(OUT, name + '.json'), 'w'), indent=1)
    if bits is not None: np.save(os.path.join(OUT, name + '_bits.npy'), bits)
    print(json.dumps(res)[:1200], flush=True)
def fft_case(M, amp, vref=0.4, fclk=FC0, rleak=1e10, extra=None):
    t, c, T = sim(N + SKIP + 2, fclk=fclk, fin=M * fclk / 4096, vref=vref, vin_amp=amp, rleak=rleak)
    b = analyze.bits_from(t, c['q'], T, vdd, N, SKIP); r = analyze.sndr(b, M, N, 128); P, A = spec(b)
    res = dict(M=M, vin_amp=amp, vref=vref, fclk=fclk, rleak=rleak, SNDR_dB=float(r['SNDR']), SFDR_dB=float(r['SFDR']), amp_dBFS=float(r['amp_dBFS']), vcm=float(c['vcm'][-1]),
               HD2_dBc=dB(A(2 * M) / A(M)) if 2 * M <= N // 2 else None, HD3_dBc=dB(A(3 * M) / A(M)) if 3 * M <= N // 2 else None, ones=float((b > 0).mean()))
    save(res, b); return res
kind, _, arg = case.partition('_')
if kind == 'ampsweep': fft_case(5, float(arg))
elif kind == 'level': fft_case(7, float(arg))
elif kind == 'leak': fft_case(7, 0.2, rleak=float(arg))
elif kind == 'fclk': fft_case(9, 0.2, fclk=float(arg) * 1e3)
elif kind == 'sens': fft_case(9, float(arg[1:]) if arg[0] == 'a' else 0.2, vref=float(arg[1:]) if arg[0] == 'v' else 0.4)
elif kind == 'speech':
    import speech_lib as sl; L = float(arg); cr, pk = sl.crest_dB(L); assert pk < 0.39, 'peak above the input range'
    dsm1.netlist = with_vin(sl.expr(L)); t, c, T = sim(N + SKIP + 2, vref=0.4); b = analyze.bits_from(t, c['q'], T, vdd, N, SKIP)
    res = sl.metrics(b, N); res['SNDR_dB'] = res['SNDR_4k_dB']; res.update(level_rms_dB_below_fs_sine=L, crest_dB=cr, peak_V=pk, bins=sl.BINS, ones=float((b > 0).mean()), vcm=float(c['vcm'][-1])); save(res, b)
elif case == 'twotone':
    a = 0.1; f1, f2 = 7 * FC0 / 4096, 9 * FC0 / 4096
    dsm1.netlist = with_vin(f"{a}*sin(2*3.14159265358979*{f1}*time) + {a}*sin(2*3.14159265358979*{f2}*time)")
    t, c, T = sim(N + SKIP + 2, vref=0.4); b = analyze.bits_from(t, c['q'], T, vdd, N, SKIP); P, A = spec(b); nb = N // 256
    sig = P[6:11].sum()
    save(dict(tone7_dBFS=dB(A(7, 1)), tone9_dBFS=dB(A(9, 1)), IM3_5_dBc=dB(A(5) / A(7)), IM3_11_dBc=dB(A(11) / A(9)), IM2_2_dBc=dB(A(2) / A(7)), IM2_16_dBc=dB(A(16) / A(9)),
              SNDR_dB=float(10 * np.log10(sig / (P[1:nb + 1].sum() - sig))), note='single coherent bins for the IM and tone readings'), b)
elif case == 'idle':
    dsm1.netlist = with_vin('0.0'); t, c, T = sim(N + SKIP + 2, vref=0.4); b = analyze.bits_from(t, c['q'], T, vdd, N, SKIP); P, A = spec(b)
    L = np.array([A(k) for k in range(1, 41)])
    save(dict(density=float((b > 0).mean()), last16=''.join(str(int(v > 0)) for v in b[-16:]), max_line_0_10kHz_dBFS=dB(L.max()), max_line_bin=int(1 + L.argmax()),
              max_line_4kHz_band_dBFS=dB(L[:16].max())), b)
elif case == 'psrr':
    fr = 11 * FC0 / 4096; rip = 0.05; o = dsm1.netlist
    def f(**k):
        s = o(**k); a = f"Vdda vdda 0 {vdd}\n"; assert a in s; return s.replace(a, f"Vdda vdda 0 dc {vdd} sin({vdd} {rip} {fr:.6g})\n")
    dsm1.netlist = f; t, c, T = sim(N + SKIP + 2, fin=7 * FC0 / 4096, vref=0.4, vin_amp=0.2)
    b = analyze.bits_from(t, c['q'], T, vdd, N, SKIP); P, A = spec(b); r = analyze.sndr(b, 7, N, 128); vin_ref = A(11, 1) * 0.4
    save(dict(ripple_V=rip, ripple_Hz=fr, input_referred_V=float(vin_ref), PSRR_dB=dB(rip / vin_ref), SNDR_dB_with_ripple=float(r['SNDR'])), b)
elif kind == 'inl':
    from cic_model import cic2, code10
    i0 = int(arg); lev = np.linspace(-0.39, 0.39, 17); Hc = int(os.environ.get('HOLD', 768)); out = []
    for i in range(i0, 17, 6):
        dsm1.netlist = with_vin(f"{lev[i]:.6f}"); t, c, T = sim(Hc, vref=0.4)
        b = (np.interp((np.arange(Hc) + 0.4) * T, t, c['q']) > vdd / 2).astype(int).tolist()
        k = np.array([code10(w) for w in cic2(b)], float)[2:]; out.append(dict(index=i, level=float(lev[i]), code_mean=float(k.mean()), code_std=float(k.std()), ones=float(np.mean(b[256:]))))
        print(out[-1], flush=True)
    save(dict(levels=out, hold=Hc))
elif kind in ('inlhold', 'inldith'):
    from cic_model import cic2, code10
    i = int(arg); lev = np.linspace(-0.39, 0.39, 17); Hc = int(os.environ.get('HOLD', 3072))
    ex = f"{lev[i]:.6f}" + (f" + 0.005*sin(2*3.14159265358979*{0.1875 * FC0:.6g}*time)" if kind == 'inldith' else '')
    dsm1.netlist = with_vin(ex); t, c, T = sim(Hc, vref=0.4)
    b = (np.interp((np.arange(Hc) + 0.4) * T, t, c['q']) > vdd / 2).astype(int).tolist()
    k = np.array([code10(w) for w in cic2(b)], float)[2:]
    save(dict(levels=[dict(index=i, level=float(lev[i]), code_mean=float(k.mean()), code_std=float(k.std()), code_sem=float(k.std() / np.sqrt(len(k))), ncodes=int(len(k)), code_min=float(k.min()), code_max=float(k.max()), ones=float(np.mean(b[256:])), method=kind)], hold=Hc))
elif case == 'power':
    ncyc = int(os.environ.get('NCYC', 192)); T = 1 / FC0
    o = dsm1.netlist; dsm1.netlist = o
    body = dsm1.netlist(fclk=FC0, vdd=vdd, vref=0.4, vin_amp=0.2, fin=7 * FC0 / 4096) + ".save i(vdda)\n" + f".control\ntran {T/40:.4g} {ncyc*T:.6g} 0 {T/40:.4g}\nwrdata OUT i(vdda)\n.endc\n"
    import simlib
    a, so = simlib.run(body, corner, temp, tag='pwrp', timeout=40000); t, i = a[:, 0], -a[:, 1]
    assert t[-1] >= 0.999 * ncyc * T, 'ngspice aborted'
    m = (t >= 64 * T) & (t <= ncyc * T); ia = (np.trapezoid if hasattr(np, 'trapezoid') else np.trapz)(i[m], t[m]) / (t[m][-1] - t[m][0])
    save(dict(ncyc=ncyc, I_avg_uA=float(ia * 1e6), P_uW=float(ia * vdd * 1e6), I_max_uA=float(i[m].max() * 1e6), I_min_uA=float(i[m].min() * 1e6),
              note='whole extracted loop: OTA, vcm replica, comparator, switches and the schematic standard-cell clock generator'))
else: sys.exit('unknown case ' + case)
