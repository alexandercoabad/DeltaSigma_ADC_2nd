"""Static (DC) test of the differential inverter OTA with its real common-mode feedback (cmfb_w, cm_rs as in sim/dsm2_fd.py): two OTAs, +-dvd/2 on the two inputs around vcm + vc.
Sweeps the differential input, records out_p, out_n, their common mode and difference, and computes from the difference curve the harmonic distortion of a sine that swings the differential output +-swing V
(the first integrator of the loop swings about +-0.36 V per side, 0.72 V differential). The same is done for ONE of the two OTAs alone (single-ended, swing +-0.36 V) for comparison.
usage: SKY130PR=... [OTA_L= OTA_WN= OTA_WP= OTA_HDR= OTA_FTR=] python3 fdota_dc.py corner temp vdd cmfb_w cm_rs mm_ota out.txt [vc_mV list]"""
import os, sys, json
os.environ.setdefault('DEVSET','1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'common'))
import numpy as np, amp_core, simlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bm_static
corner, temp, vdd, cw, crs, mm, outf = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
vcs = [float(x) for x in sys.argv[8].split(',')] if len(sys.argv) > 8 else [-5.0]
m = amp_core.mos; k = 4.0
def build(vc):
    s = f"Vdda vdda 0 {vdd}\n"
    s += m("rhp",'p','rcp','0','vdda','vdda',amp_core.HDR_W/k,0.5)+m("rp",'p','vcm','vcm','rcp','rcp',amp_core.WP/k,amp_core.L)
    s += m("rn",'n','vcm','vcm','rcn','0',amp_core.WN/k,amp_core.L)+m("rhn",'n','rcn','vdda','0','0',amp_core.FTR_W/k,0.5)
    for sd, sg in (('p', +1), ('n', -1)):
        sc = 1.0 + (mm if sd == 'n' else 0.0)
        s += m(f"hp{sd}",'p',f"vcp{sd}",'0','vdda','vdda',amp_core.HDR_W*sc,0.5)+m(f"p{sd}",'p',f"out{sd}",f"g{sd}",f"vcp{sd}",f"vcp{sd}",amp_core.WP*sc,amp_core.L)
        s += m(f"n{sd}",'n',f"out{sd}",f"g{sd}",f"vcn{sd}",'0',amp_core.WN*sc,amp_core.L)+m(f"hn{sd}",'n',f"vcn{sd}",'vdda','0','0',amp_core.FTR_W*sc,0.5)
        s += f"Bg{sd} g{sd} 0 V = v(vcm) + {vc*1e-3} + {sg}*v(dvd)/2\n"
    if cw:
        sc_c = cw/amp_core.WP
        s += f"Rcmp outp cmn {crs}\nRcmn outn cmn {crs}\n"
        for sx in ('p','n'):
            s += m(f"chp{sx}",'p',f"cvp{sx}",'0','vdda','vdda',amp_core.HDR_W*sc_c,0.5)+m(f"cp{sx}",'p',f"out{sx}",'cmn',f"cvp{sx}",f"cvp{sx}",amp_core.WP*sc_c,amp_core.L)
            s += m(f"cn{sx}",'n',f"out{sx}",'cmn',f"cvn{sx}",'0',amp_core.WN*sc_c,amp_core.L)+m(f"chn{sx}",'n',f"cvn{sx}",'vdda','0','0',amp_core.FTR_W*sc_c,0.5)
    s += "Vdvd dvd 0 0\n.control\nsave all\ndc Vdvd -0.03 0.03 0.0001\nwrdata OUT v(dvd) v(outp) v(outn) v(vcm)\nquit\n.endc\n"
    return s
def hd(x, y, amp_out, x0=0.0):
    """HD2, HD3 (dBc) and input amplitude of a sine around x0 whose output swing about y(x0) is +-amp_out (largest amplitude that stays inside the swing on both sides)."""
    xs = np.linspace(x.min(), x.max(), 400001); ys = np.interp(xs, x, y); y0 = np.interp(x0, xs, ys)
    ok = np.abs(ys - y0) <= amp_out; xa = min(abs(xs[ok].min()-x0), abs(xs[ok].max()-x0))
    n = 8192; xin = x0 + xa*np.sin(2*np.pi*np.arange(n)/n); yo = np.interp(xin, x, y)
    c = np.abs(np.fft.rfft(yo))/n*2
    return 20*np.log10(c[2]/c[1]), 20*np.log10(c[3]/c[1]), xa
res = []
for vc in vcs:
    a, _ = simlib.run(build(vc), corner=corner, temp=temp, tag='fdota')
    dvd, op, on, vcm = a[:,1], a[:,3], a[:,5], a[:,7]
    cm = (op+on)/2 - vcm; df = op - on
    i0 = np.argmin(abs(dvd)); g_d = np.gradient(df, dvd); g_s = np.gradient(op, dvd)
    h2d, h3d, xad = hd(dvd, df, 0.72)           # differential, +-0.72 V differential swing (= +-0.36 V per side)
    xs0 = float(np.interp(0.0, (op-vcm)[::-1], dvd[::-1]))      # input at which the single side's output sits at vcm
    h2s, h3s, xas = hd(dvd, op-vcm, 0.36, xs0)           # one side alone, +-0.36 V about that point
    # what matters is the closed loop, not an open-loop sine: put the static curve into the behavioural loop (sim/bm_static.py, same Cs/Ci as the design)
    LP = {}
    if cw == 0:   # single-ended reference: one side alone, e = vc + dvd/2
        LP['loop_SE'] = bm_static.metrics(bm_static.run((vc*1e-3 + dvd/2, op - vcm), amp=0.15, vref=0.3)[0])
    else:         # differential: e = dvd (difference of the two gates), out = op - on; the signal and the reference are doubled
        LP['loop_DIFF'] = bm_static.metrics(bm_static.run((dvd, df), amp=0.30, vref=0.60)[0])
    r = dict(vc_mV=vc, loop={k: {a: round(float(b), 1) for a, b in v.items()} for k, v in LP.items()}, cm_at_0_mV=cm[i0]*1e3, cm_min_mV=cm.min()*1e3, cm_max_mV=cm.max()*1e3, diff_gain_peak=float(abs(g_d).max()), diff_gain_at0=float(abs(g_d[i0])),
             se_gain_peak=float(abs(g_s).max()), HD2_diff_dBc=h2d, HD3_diff_dBc=h3d, HD2_single_dBc=h2s, HD3_single_dBc=h3s, in_amp_diff_mV=xad*1e3, in_amp_single_mV=xas*1e3,
             diff_out_range=[float(df.min()), float(df.max())], idd_note='see loop runs')
    print(json.dumps(r)); res.append(r)
    np.savetxt(outf.replace('.txt', f'_vc{vc:g}.txt'), np.c_[dvd, op-vcm, on-vcm], fmt='%.7g')
json.dump(res, open(outf.replace('.txt','.json'),'w'), indent=1)
