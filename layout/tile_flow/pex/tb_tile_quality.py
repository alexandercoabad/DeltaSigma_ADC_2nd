"""Audio-oriented checks on the extracted (pruned) laid-out modulator, tt/27 C/3.3 V unless a corner is given: input level sweep, idle tone with a small DC input, supply-ripple rejection.
Same bench as tb_top_sndr.py (1.024 MHz, N = 4096 + 64 start-up, q sampled 0.4 T after each clock edge, Hann window, band 0..4 kHz = 16 bins) except:
  lvl_*   : sine of the given level (dBFS re vref 0.8 V) at bin 7 (1.75 kHz), vin/vref referenced to vcm as in tb_top_sndr.py
  idle_dc : DC input +3.2 mV (density 0.502, idle tone expected near 2 kHz), no sine
  psrr    : vin, vrp, vrn are FIXED voltages (vcm0 +/- ...), not referenced to the vcm replica, and vdda carries a 50 mV peak sine at bin 11 (2.75 kHz) on top of 3.3 V
usage: tb_top_quality.py CASE   -> results/quality_<case>.json, results/quality_<case>_bits.txt   (about 50 min each)"""
import sys, os, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'common')); import simlib
def check_complete(a, so, ncyc, T):
    if a[-1, 0] < ncyc*T*0.999: raise RuntimeError('ngspice stopped early at %.4g of %.4g s:\n%s' % (a[-1, 0], ncyc*T, so[-600:]))
VREF = 0.8; N = int(os.environ.get('NB', 4096)); START = 64; F = 1.024e6; T = 1/F; VCM0 = 1.631
CASES = {'lvl_m60': dict(A=VREF*10**(-60/20)), 'lvl_m40': dict(A=VREF*10**(-40/20)), 'lvl_m20': dict(A=VREF*10**(-20/20)), 'lvl_m3': dict(A=VREF*10**(-3/20)),
         'idle_dc': dict(A=0.0, dc=0.0032), 'psrr': dict(A=0.4, vsup=0.05, vsup_bin=11, fixed=True),
         'idle_dc6': dict(A=0.0, dc=0.0064), 'idle_dc6_d4': dict(A=0.0, dc=0.0064, dith=0.004), 'idle_dc6_d12': dict(A=0.0, dc=0.0064, dith=0.012), 'idle_dc6_d20': dict(A=0.0, dc=0.0064, dith=0.020), 'idle_dc6_d2': dict(A=0.0, dc=0.0064, dith=0.002), 'idle_dith40': dict(A=0.0, dc=0.0032, dith=0.04), 'idle_dith4': dict(A=0.0, dc=0.0032, dith=0.004), 'lvl_m40_dith4': dict(A=VREF*10**(-40/20), dith=0.004)}
def spectrum(bits):
    x = np.asarray(bits, float)*2 - 1; w = np.hanning(len(x)); X = np.abs(np.fft.rfft((x - x.mean())*w))**2; return X, (w.sum()/2)**2*1.5
def analyse(bits, A, fin_bin=7, extra_bin=None):
    X, pfs = spectrum(bits); band = len(bits)//(2*128); r = {}
    mask = np.ones(band+1, bool); mask[:2] = False
    if A > 0:
        sig = X[fin_bin-2:fin_bin+3].sum(); mask[fin_bin-2:fin_bin+3] = False; r['signal_dBFS'] = round(float(10*np.log10(sig/pfs)), 2)
    ex = 0.0
    if extra_bin: ex = X[extra_bin-2:extra_bin+3].sum(); r['ripple_tone_dBFS'] = round(float(10*np.log10(ex/pfs)), 2); mask[extra_bin-2:extra_bin+3] = False
    noise = X[:band+1][mask].sum(); r['noise_in_band_dBFS'] = round(float(10*np.log10(noise/pfs)), 2)
    if A > 0: r['sndr_dB'] = round(float(10*np.log10(sig/noise)), 2)
    k = np.argmax(np.where(mask, X[:band+1], 0)); r['largest_other_bin'] = int(k); r['largest_other_bin_Hz'] = round(float(k*F/len(bits)), 1); r['largest_other_dBFS'] = round(float(10*np.log10(X[k-1:k+2].sum()/pfs)), 2)
    if A > 0: r['spur_below_signal_dB'] = round(r['signal_dBFS'] - r['largest_other_dBFS'], 1)
    return r
def run(case, corner='tt', temp=27.0, vdd=3.3):
    c = CASES[case]; A = c['A']; dc = c.get('dc', 0.0); fin = 7*F/N; fs_ = c.get('vsup_bin', 0)*F/N
    inc = os.path.join(HERE, 'tile_pex_pruned.spice'); ncyc = N + START
    b = f".include {inc}\nVclk clk 0 PULSE(0 {vdd} 0 {T/400:.3g} {T/400:.3g} {T/2 - T/400:.6g} {T:.6g})\n"
    b += (f"Vdda vdda 0 SIN({vdd} {c['vsup']} {fs_:.9g})\n" if 'vsup' in c else f"Vdda vdda 0 {vdd}\n")
    if c.get('fixed'):
        b += f"Bvin vin 0 V = {VCM0} + {A}*sin(2*3.14159265358979*{fin:.9g}*time)\nBvrp vrp 0 V = {VCM0 + VREF}\nBvrn vrn 0 V = {VCM0 - VREF}\n"
    else:
        b += f"Bvin vin 0 V = v(vcm) + {dc} + {A}*sin(2*3.14159265358979*{fin:.9g}*time) + v(dith)\nBvrp vrp 0 V = v(vcm) + {VREF}\nBvrn vrn 0 V = v(vcm) - {VREF}\n"
    if 'dith' in c:
        rng = np.random.default_rng(12345); d = rng.uniform(-c['dith'], c['dith'], ncyc + 2); tr = T/100
        pts = ' '.join(f'{k*T:.9g} {d[k]:.5g} {(k+1)*T - tr:.9g} {d[k]:.5g}' for k in range(ncyc + 1))
        b += f"Vdith dith 0 PWL({pts})\n"
    else:
        b += "Vdith dith 0 0\n"
    b += (f"Rleak out g {os.environ['LEAK']}\n" if os.environ.get("LEAK") else "") + f"Xd vdda 0 clk vin vrp vrn vcm q qb g out dsm_top_pex\n.options reltol=1e-4 vntol=1e-7 {os.environ.get('SOLVEROPT', '')}\n.control\nsave v(q) v(out)\ntran {T/int(os.environ.get('DIV', 50)):.6g} {ncyc*T:.6g} 0 {T/int(os.environ.get('DIV', 50)):.6g}\nwrdata OUT v(q) v(out)\n.endc\n"
    a, so = simlib.run(b, corner, temp, tag='qual', timeout=20000); check_complete(a, so, ncyc, T); t = a[:, 0]
    bits = [float(np.interp((k + 0.4)*T, t, a[:, 1])) > vdd/2 for k in range(START, ncyc)]
    r = dict(case=case, corner=corner, temp=temp, vdd=vdd, N=N, amp_V=A, amp_dBFS=(round(20*np.log10(A/VREF), 1) if A > 0 else None), dc_V=dc, density=round(float(np.mean(bits)), 4), out_V=[round(float(a[:, 3].min()), 3), round(float(a[:, 3].max()), 3)])
    r.update(analyse(bits, A, 7, c.get('vsup_bin')))
    X, pfs = spectrum(bits); k10 = int(10000*len(bits)/F); m = np.ones(k10+1, bool); m[:2] = False
    if A > 0: m[5:10] = False
    kk = int(np.argmax(np.where(m, X[:k10+1], 0))); r['max_bin_0_10kHz_Hz'] = round(float(kk*F/len(bits)), 1); r['max_bin_0_10kHz_dBFS'] = round(float(10*np.log10(max(X[kk-1:kk+2].sum(), 1e-300)/pfs)), 2)
    if 'vsup' in c:
        # equivalent input amplitude of the ripple tone: ripple tone power relative to the signal tone (signal amplitude A)
        eq = A*10**((r['ripple_tone_dBFS'] - r['signal_dBFS'])/20); r['ripple_V_peak'] = c['vsup']; r['ripple_input_referred_V'] = round(float(eq), 6); r['psrr_dB'] = round(float(20*np.log10(c['vsup']/eq)), 1)
    return r, bits
if __name__ == '__main__':
    case = sys.argv[1]; corner = sys.argv[2] if len(sys.argv) > 2 else 'tt'
    r, bits = run(case, corner); print(json.dumps(r)); tag = case if corner == 'tt' else f'{case}_{corner}'
    json.dump(r, open(os.path.join(HERE, 'results', f'tilequality_{tag}.json'), 'w'), indent=1); open(os.path.join(HERE, 'results', f'quality_{tag}_bits.txt'), 'w').write(''.join('1' if x else '0' for x in bits))
