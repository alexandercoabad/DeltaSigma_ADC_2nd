"""Run the 2nd-order SC loop in ngspice and measure SNDR (coherent FFT, periodic Hann).
usage: python3 sim/run_dsm2.py [corner] [N] [M] [out.json] [key=val ...]     keys: cs1 ci1 cs2 ci2 tg_scale vref vin_amp rleak ota_scale2 temp vdd real_latch lat_vos cvcm comp_gain nfac sref seed (nfac = kT/C noise factor, 0 = noiseless; sref = reference noise in V)
Needs SKY130PR (skywater-pdk-libs-sky130_fd_pr checkout) and ngspice."""
import os, sys, json, time, numpy as np
os.environ.setdefault('DEVSET', '1v8')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'common'))
import dsm2_fd as dsm2_sc, simlib
corner = sys.argv[1] if len(sys.argv) > 1 else 'tt'; N = int(sys.argv[2]) if len(sys.argv) > 2 else 8192; M = int(sys.argv[3]) if len(sys.argv) > 3 else 3
outf = sys.argv[4] if len(sys.argv) > 4 else 'dsm2_result.json'
kw = {k: float(v) for k, v in (a.split('=') for a in sys.argv[5:])}
temp = kw.pop('temp', 27.0); vdd = kw.pop('vdd', 1.8); osr = int(kw.pop('osr', 256)); fclk = kw.pop('fclk', 1.024e6); skip = int(kw.pop('skip', 128))
reltol = float(kw.pop('reltol', 1e-4)); abstol = float(kw.pop('abstol', 1e-13)); vntol = float(kw.pop('vntol', 1e-7)); dtdiv = float(kw.pop('dtdiv', 200))   # simulator accuracy (added 25 Dec): defaults are the values used so far
method = int(kw.pop('method', 0)); itl4 = int(kw.pop('itl4', 0)); gmin = kw.pop('gmin', 0.0)      # 26 Dec: method 0 = gear (default so far), 1 = trapezoidal; itl4 / gmin 0 = ngspice default
fin = M*fclk/N; T = 1/fclk; ncyc = N + skip + 2
netl = dsm2_sc.netlist(fclk=fclk, vdd=vdd, fin=fin, ncyc=ncyc, **kw)
# 26 Dec: ngspice can stop early ("timestep too small") and the old script then padded the rest of the record with the last value (np.interp holds it), which looked like a loop stuck at -1 for the rest of the
# run (ss/-40, tone bin 7, seed 1: the data end at clock 3983.47 of 8322). The run is now checked for completeness; an incomplete run is repeated with the next solver setting of the ladder below and, if all
# fail, reported as SIM_ABORTED instead of being analysed. A key=val given on the command line (method, reltol, itl4, gmin, dtdiv) sets the FIRST attempt; later attempts use the ladder.
LADDER = [dict(method=method, reltol=reltol, itl4=itl4, gmin=gmin, dtdiv=dtdiv),
          dict(method=0, reltol=reltol, itl4=100, gmin=1e-11, dtdiv=dtdiv),
          dict(method=1, reltol=reltol, itl4=0, gmin=0.0, dtdiv=dtdiv),
          dict(method=0, reltol=2e-4, itl4=100, gmin=1e-11, dtdiv=400.0)]
# 29 Dec (dsm2-v33w): the stops are deterministic for a given netlist and setting but look random across settings (about 10 % per attempt in dsm2-v33v), so 8 more attempts with other
# max-step values (gear, default tolerances) are appended. Complete runs still use attempt 1 (or the first attempt that completes), so finished rows are unchanged.
for _d in (150.0, 250.0, 300.0, 350.0, 500.0, 600.0, 800.0, 1000.0):
    LADDER.append(dict(method=0, reltol=reltol, itl4=0, gmin=0.0, dtdiv=_d))
if os.environ.get('NO_RETRY'): LADDER = LADDER[:1]
t0 = time.time(); attempts = []; complete = False
for att, L in enumerate(LADDER, start=1):
    opt = (f"method=gear " if L['method'] == 0 else "") + f"reltol={L['reltol']:g} abstol={abstol:g} vntol={vntol:g}" + (f" itl4={L['itl4']}" if L['itl4'] else "") + (f" gmin={L['gmin']:g}" if L['gmin'] else "")
    body = netl + f"""
.options {opt}
.control
save v(q) v(out1p) v(out1n) v(out2p) v(out2n) v(vcm) v(dacp) v(h) i(Vdda)
tran {T/L['dtdiv']:.6g} {ncyc*T:.6g} 0 {T/L['dtdiv']:.6g}
wrdata OUT v(q) v(out1p) v(out1n) v(out2p) v(out2n) v(vcm) v(dacp) v(h) i(Vdda)
.endc
"""
    try:
        a, so = simlib.run(body, corner=corner, temp=temp, tag='dsm2', timeout=int(os.environ.get('SIMTIMEOUT', 3000)))
        end_clock = float(a[-1, 0]/T)
    except Exception as e:
        a, so, end_clock = None, str(e)[-300:], 0.0
    complete = a is not None and end_clock >= skip + N + 1
    attempts.append(dict(opt=opt, end_clock=round(end_clock, 2), complete=bool(complete)))
    print(f"attempt {att}: {opt}: simulation ended at clock {end_clock:.2f} of {ncyc} -> {'complete' if complete else 'INCOMPLETE'}", flush=True)
    if complete: break
if not complete:
    res = dict(corner=corner, temp=temp, N=N, M=M, SIM_ABORTED=True, sim_attempts=attempts, **kw)
    json.dump(res, open(outf, 'w'), indent=1); print(json.dumps(res)); sys.exit(3)
t = a[:, 0]; q = a[:, 1]; o1 = a[:, 3]; o1n = a[:, 5]; o2 = a[:, 7]; o2n = a[:, 9]; vcm = a[:, 11]; dacv = a[:, 13]; hv = a[:, 15]; idd = -a[:, 17]   # supply current of Vdda (OTAs, vcm replica, latch; the ideal clock pulses are not on this supply)
idx = (np.arange(skip, skip+N) + 0.4)*T
bits = np.where(np.interp(idx, t, q) > vdd/2, 1.0, -1.0)
# Consistency check (added 24 Dec): the bit seen at 0.4 T (what the decimator gets) must equal the bit the DAC feeds back at 0.75 T. A mismatch or a mid-level latch node means the
# comparator/latch was metastable (the behavioural comparator has finite gain and the latch no regeneration): one such sample is a spectral impulse of about -60 dBc per bin at N = 8192.
fb = np.where(np.interp(idx + 0.35*T, t, dacv) > np.interp(idx + 0.35*T, t, vcm), 1.0, -1.0)
hl = np.interp(idx - 0.15*T, t, hv); n_mismatch = int((fb != bits).sum()); n_mid = int(((hl > 0.3) & (hl < vdd - 0.3)).sum())
w = np.hanning(N+1)[:-1]
# Remove the WINDOW-WEIGHTED mean, not the plain mean (26 Dec). With the plain mean, the edge term of the noise-shaped stream (sum of the shaped error over a finite record, O(1) per record) is not removed
# from the Hann-windowed DC, and it leaks into bin 1 as a spur of about -72 dBc at N = 8192 (-78 at 16384), which then sets the SNDR of any tone away from bin 3 (it is hidden inside the signal window at bin 3).
nb = N//(2*osr)
def _sndr(xx):
    PP = np.abs(np.fft.rfft(xx*w))**2; PP[0] = 0
    return PP, 10*np.log10(PP[M-3:M+4].sum()/(PP[1:nb+1].sum() - PP[M-3:min(M+3, nb)+1].sum()))
P, sndr = _sndr(bits - (bits*w).sum()/w.sum()); _, sndr_plainmean = _sndr(bits - bits.mean()); msk = t > skip*T
res = dict(corner=corner, temp=temp, vdd=vdd, N=N, M=M, osr=osr, fclk=fclk, fin=fin, band_bins=nb, reltol=reltol, dtdiv=dtdiv, **kw, SNDR_dB=float(sndr), SNDR_plainmean_dB=float(sndr_plainmean), ENOB=float((sndr-1.76)/6.02),
           vcm=float(vcm[-1]), out1_min=float(o1[msk].min()), out1_max=float(o1[msk].max()), out2_min=float(o2[msk].min()), out2_max=float(o2[msk].max()),
           out1_swing_vref=float((o1[msk].max()-o1[msk].min())/2/kw.get('vref', 0.4)), out2_swing_vref=float((o2[msk].max()-o2[msk].min())/2/kw.get('vref', 0.4)), sim_s=round(time.time()-t0, 1), sim_attempts=attempts, sim_end_clock=round(end_clock, 2), n_feedback_mismatch=n_mismatch, n_latch_midlevel=n_mid, mismatch_samples=[int(i) for i in np.nonzero(fb != bits)[0][:20]])
# clipping / slew diagnostics (added 25 Dec): out1 and out2 sampled at the end of phase 2 (0.95 T); fraction of cycles inside 0.15 V of either rail; a 64-cycle full-resolution waveform is saved as *_wave.npz
for nm, v in (('out1', o1), ('out2', o2)):
    e = np.interp(idx + 0.55*T, t, v); res[nm + '_frac_low'] = float((e < 0.15).mean()); res[nm + '_frac_high'] = float((e > vdd - 0.15).mean()); res[nm + '_p01'] = float(np.percentile(e, 1)); res[nm + '_p99'] = float(np.percentile(e, 99))
d1 = o1 - o1n; d2 = o2 - o2n; res['diff_out1_swing_vref'] = float((d1[msk].max()-d1[msk].min())/2/(2*kw.get('vref', 0.4))); res['diff_out2_swing_vref'] = float((d2[msk].max()-d2[msk].min())/2/(2*kw.get('vref', 0.4)))
mid = (t > (skip + N//2)*T) & (t < (skip + N//2 + 64)*T)
_ts = t[msk]; res['Idd_uA_mean'] = float(getattr(np, "trapezoid", getattr(np, "trapz", None))(idd[msk], _ts)/(_ts[-1]-_ts[0])*1e6)   # mean analog supply current over the run (added 25 Dec)
np.savez_compressed(outf.replace('.json', '_wave.npz'), t=t[mid], out1n=o1n[mid], out2n=o2n[mid], out1=o1[mid], out2=o2[mid], vcm=vcm[mid], dac=dacv[mid], q=q[mid])
print(json.dumps(res)); json.dump(res, open(outf, 'w'), indent=1); np.save(outf.replace('.json', '_P.npy'), P); np.save(outf.replace('.json', '_bits.npy'), bits.astype(np.int8))
