"""2nd-order 1-bit switched-capacitor delta-sigma modulator, Sky130 core (01v8) devices, 1.8 V, ngspice.
Two integrators on the self-biased inverter OTA of the 1.8 V project (20/20 um, L 0.5 um, header 60 / footer 20 um), transmission-gate switches,
a vcm replica, a 1-bit DAC mux. Same topology and timing as the first-order loop (1.8 V repo dsm1/sim/dsm1.py), twice:
  x1[n+1] = x1[n] + a1 (u[n]  - b[n]),   x2[n+1] = x2[n] + a2 (x1[n] - b[n]),   b[n] = sgn(x2[n])   (all in units of Vref; a = Cs/Ci)
Integrator 2 samples the output of integrator 1 in phi1, so it sees the old x1 (delaying), as in model/dsm2_behav.py.
TRANSISTOR LEVEL: both OTAs (core + header/footer), the vcm replica, every switch, the DAC mux, the bit latch switch and buffers.
IDEAL / BEHAVIOURAL (declared): clock phases (PULSE sources) in the default run, comparator decision (tanh of out2 - vcm), Vin and +-Vref sources
(referenced to the replica vcm), capacitors (no parasitics), 10 GOhm leak resistors from each OTA output to its input (stand-in for a pseudo-resistor).
Noise (optional, added 24 Dec): ngspice transient has no MOS noise, so noise is injected behaviourally as pre-sampled Gaussian values held for one clock each:
  nfac  : input-referred kT/C noise of the first integrator, rms sqrt(nfac kT / Cs1) added in series with the input, and sqrt(nfac kT / Cs2) in series with the second sampling path
          (nfac = 2: kT/C sampled in both phases; larger values stand in for OTA and switch noise); sref : rms reference noise in V (added to vref, same on both references); seed.
Not modelled: 1/f noise, comparator noise, layout parasitics, mismatch."""
import os, sys
os.environ.setdefault('DEVSET', '1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'common'))
import amp_core

def phases(T, vdd, a_end=0.44, b_end=0.47, p2_start=0.52, gb=0.0):
    tr = T/float(os.environ.get('PHASE_TR_DIV', '400'))
    def pul(name, a, b, hi=vdd, lo=0.0):
        td, pw = a*T, (b-a)*T - tr
        return f"V{name} {name} 0 PULSE({lo} {hi} {td:.6g} {tr:.3g} {tr:.3g} {pw:.6g} {T:.6g})\n"
    # gb = gate boost in V (TEST ONLY): the sampling and transfer switch gates swing from -gb to vdd+gb instead of 0 to vdd (nfet gate high = vdd+gb, pfet gate low = -gb); stresses 1.8 V devices above 1.8 V.
    s  = pul('p1a', 0.02, a_end, hi=vdd+gb) + pul('p1', 0.02, b_end, hi=vdd+gb) + pul('p2', p2_start, 0.97, hi=vdd+gb) + pul('pl', 0.10, 0.20)
    s += pul('p1ab', 0.02, a_end, hi=-gb, lo=vdd) + pul('p1b', 0.02, b_end, hi=-gb, lo=vdd)
    s += pul('p2b', p2_start, 0.97, hi=-gb, lo=vdd) + pul('plb', 0.10, 0.20, hi=0, lo=vdd)
    return s

def netlist(fclk=1.024e6, vdd=1.8, cs1=3.5e-12, ci1=10e-12, cs2=2e-12, ci2=4e-12, rleak=1e10, vref=0.4, vin_amp=0.2, fin=375.0,
            comp_gain=30000.0, tg_scale=2.0, vin_levels=None, hold_cycles=1024, ota_scale2=1.0, ideal_sw=0.0, ideal_ota=0.0, cvcm=0.0, real_latch=0.0, lat_vos=0.0, a_end=0.44, b_end=0.47, p2_start=0.52, nfac=0.0, sref=0.0, gboost=0.0, seed=1, ncyc=0, temp_k=300.0, rst_cyc=0.0, ic_v=-1.0):
    # DEBUG options: ideal_sw = Ron in ohm of ideal voltage-controlled switches replacing every transmission gate (0 = real TGs);
    # ideal_ota = gain of an ideal inverting amplifier around vcm (soft limit +-0.9 V) replacing both OTAs (0 = real inverter OTAs)
    T = 1.0/fclk
    KB = 1.380649e-23
    def held(name, n1, n0, rms, sd):
        # PWL voltage source n1-n0: one Gaussian value (rms) per clock, held over the clock (changes at the clock boundary, when no sampling switch is closing)
        import numpy as _np
        v = _np.random.default_rng(sd).normal(0.0, rms, int(ncyc) + 2)
        pts = [f"{k*T:.9g} {v[k]:.9e} {(k+1)*T-3e-9:.9g} {v[k]:.9e}" for k in range(len(v))]
        out = f"V{name} {n1} {n0} PWL(\n"
        for i in range(0, len(pts), 4): out += "+ " + " ".join(pts[i:i+4]) + "\n"
        return out + "+ )\n"
    def tg(name, a, b, en, enb, sc=None):
        if ideal_sw and not any(name.startswith(r) for r in os.environ.get('REALSW', '').split(',') if r):   # REALSW=sin,st1,... keeps those switch groups as real TGs (bisection)
            return f"S{name} {a} {b} {en} 0 swm{name}\n.model swm{name} sw vt={vdd/2} vh=0.05 ron={ideal_sw} roff=1e13\n"
        sc = tg_scale if sc is None else sc
        for kv in os.environ.get('TGSCALES', '').split(','):      # per-switch width override, e.g. TGSCALES=sin=4,st2=2 (prefix match on the switch name)
            if '=' in kv and name.startswith(kv.split('=')[0]): sc = float(kv.split('=')[1])
        amp_core.TG_WN, amp_core.TG_WP = amp_core.TG_BASE_WN*sc, amp_core.TG_BASE_WP*sc
        return amp_core.tg(name, a, b, en, enb)
    s = f"Vdda vdda 0 {vdd}\n" + phases(T, vdd, a_end, b_end, p2_start, gboost)
    if cvcm: s += f"Cvcm vcm 0 {cvcm}\n"        # decoupling capacitor on the common-mode node
    if rst_cyc:   # 29 Dec: start-up reset. A transmission gate across each integrator capacitor (g to out) is closed for the first rst_cyc clocks, then opened; with it closed the OTA is in unity feedback and settles at its own trip point.
        s += f"Vrst rst 0 PWL(0 {vdd} {rst_cyc*T:.6g} {vdd} {rst_cyc*T+2e-9:.6g} 0)\nVrstb rstb 0 PWL(0 0 {rst_cyc*T:.6g} 0 {rst_cyc*T+2e-9:.6g} {vdd})\n"
    k = 4.0                                                          # vcm replica = 1/4 of the OTA
    s += amp_core.mos("rhp",'p','rcp','0','vdda','vdda', amp_core.HDR_W/k, 0.5)
    s += amp_core.mos("rp", 'p','vcm','vcm','rcp','rcp', amp_core.WP/k, amp_core.L)
    s += amp_core.mos("rn", 'n','vcm','vcm','rcn','0',   amp_core.WN/k, amp_core.L)
    s += amp_core.mos("rhn",'n','rcn','vdda','0','0',    amp_core.FTR_W/k, 0.5)
    n2 = bool(nfac)
    for i, (cs, ci, vin_node, sc) in enumerate(((cs1, ci1, 'vin', 1.0), (cs2, ci2, 'in2' if nfac else 'out1', ota_scale2)), start=1):
        g, out, t, b = f"g{i}", f"out{i}", f"t{i}", f"b{i}"
        if ideal_ota:
            # ideal amplifier behind 1 kohm into 50 fF (pole at 3 GHz, settling still complete) and 5 fF on the input: a zero-impedance source in a capacitor loop made ngspice abort
            if os.environ.get('OTA_TBL'):     # static transfer curve of the real OTA (sim/ota_table.py): out = vcm + pwl(v(g) - vcm), memoryless
                pts = ",".join(" ".join(l.split()[:2]).replace(" ", ",") for l in open(os.environ['OTA_TBL']) if l.strip())
                bsrc = f"v(vcm) + pwl(v({g})-v(vcm),{pts})"
            else: bsrc = f"v(vcm) - 0.9*tanh({ideal_ota}*(v({g})-v(vcm))/0.9)"
            s += f"Bota{i} oi{i} 0 V = {bsrc}\nRota{i} oi{i} {out} 1k\nCpo{i} {out} 0 50f\nCpg{i} {g} 0 5f\n"
        else:
            s += amp_core.mos(f"hp{i}",'p',f"vcp{i}",'0','vdda','vdda', amp_core.HDR_W*sc, 0.5)
            s += amp_core.mos(f"p{i}", 'p',out,g,f"vcp{i}",f"vcp{i}", amp_core.WP*sc, amp_core.L)
            s += amp_core.mos(f"n{i}", 'n',out,g,f"vcn{i}",'0',      amp_core.WN*sc, amp_core.L)
            s += amp_core.mos(f"hn{i}",'n',f"vcn{i}",'vdda','0','0', amp_core.FTR_W*sc, 0.5)
        s += f"Cs{i} {t} {b} {cs}\nCi{i} {g} {out} {ci}\nRleak{i} {out} {g} {rleak}\n"
        if rst_cyc: s += tg(f"rst{i}", g, out, "rst", "rstb", sc=1.0)
        s += tg(f"sin{i}", vin_node, b, "p1", "p1b")
        s += tg(f"st1{i}", "vcm", t, "p1a", "p1ab")
        s += tg(f"sb2{i}", "dac", b, "p2", "p2b")
        s += tg(f"st2{i}", t, g, "p2", "p2b")
    if ic_v >= 0:   # 29 Dec: forced initial state (start-up test): both integrator nodes of both stages start at ic_v volts (the operating point is solved with them fixed, then released)
        s += ".ic " + " ".join(f"v({n})={ic_v}" for n in ("out1", "g1", "out2", "g2")) + "\n"
    s += tg("dp","vrp","dac","q","qb") + tg("dn","vrn","dac","qb","q")
    vn1 = f" + v(nz1)" if nfac else ""
    if nfac:
        s += held("nz1", "nz1", "0", (nfac*KB*temp_k/cs1)**0.5, 1000*int(seed)+1)
        s += held("nz2", "in2", "out1", (nfac*KB*temp_k/cs2)**0.5, 1000*int(seed)+2)
    vnr = ""
    if sref:
        s += held("nzr", "nzr", "0", sref, 1000*int(seed)+3); vnr = "nzr"
    if vin_levels is not None:
        H = hold_cycles/fclk; pts = ",".join(f"{j*H:.9g},{l:.6f},{(j+1)*H-2e-9:.9g},{l:.6f}" for j, l in enumerate(vin_levels))
        s += f"Bvin vin 0 V = v(vcm) + pwl(time,{pts})\n"
    else:
        s += f"Bvin vin 0 V = v(vcm) + {vin_amp}*sin(2*3.14159265358979*{fin}*time){vn1}\n"
    s += (f"Bvrp vrp 0 V = v(vcm) + {vref} + v(nzr)\nBvrn vrn 0 V = v(vcm) - {vref} - v(nzr)\n" if sref else f"Bvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n")
    if real_latch:
        # TRANSISTOR-LEVEL comparator (replaces tanh + hold switch): StrongARM dynamic latch, clocked by 'pl' (evaluate 0.10 T to 0.20 T, reset otherwise),
        # then a NAND SR latch that holds the decision until the next evaluation, then the same two inverters. lp falls when out2 > vcm (+ decision).
        # lat_vos = offset in V in series with the out2 input (comparator offset test). Kickback into out2 through the input gates is modelled; mismatch and noise are not.
        m = amp_core.mos
        s += (f"Vlos cin out2 {lat_vos}\n" if lat_vos else "Rlos cin out2 1\n")
        s += m("lt",'n','ltail','pl','0','0',4.0,0.15) + m("l1",'n','lx1','cin','ltail','0',4.0,0.3) + m("l2",'n','lx2','vcm','ltail','0',4.0,0.3)
        s += m("l3",'n','lp','ln','lx1','0',2.0,0.15) + m("l4",'n','ln','lp','lx2','0',2.0,0.15)
        s += m("l5",'p','lp','ln','vdda','vdda',2.0,0.15) + m("l6",'p','ln','lp','vdda','vdda',2.0,0.15)
        for nm, nd in (("l7","lp"),("l8","ln"),("l9","lx1"),("l10","lx2")): s += m(nm,'p',nd,'pl','vdda','vdda',1.0,0.15)
        s += "Clp lp 0 5f\nCln ln 0 5f\n"
        # NAND SR latch: sq = NAND(lp, sqb), sqb = NAND(ln, sq)
        for out, a, b, tag in (("sq","lp","sqb","s1"),("sqb","ln","sq","s2")):
            s += m(tag+"pa",'p',out,a,'vdda','vdda',2.0,0.15) + m(tag+"pb",'p',out,b,'vdda','vdda',2.0,0.15)
            s += m(tag+"na",'n',out,a,f"{tag}m",'0',2.0,0.15) + m(tag+"nb",'n',f"{tag}m",b,'0','0',2.0,0.15)
        s += "Bh h 0 V = v(sq)\n"
        s += amp_core.mos("i1p",'p','qb','sq','vdda','vdda', 4.0, 0.5) + amp_core.mos("i1n",'n','qb','sq','0','0', 2.0, 0.5)
        s += amp_core.mos("i2p",'p','q','qb','vdda','vdda', 4.0, 0.5) + amp_core.mos("i2n",'n','q','qb','0','0', 2.0, 0.5)
        return s
    s += f"Bcmp cmp 0 V = {vdd}/2*(1+tanh({comp_gain}*(v(out2)-v(vcm))))\n"
    s += tg("lat","cmp","h","pl","plb")
    s += "Ch h 0 50f\n"
    s += amp_core.mos("i1p",'p','qb','h','vdda','vdda', 4.0, 0.5) + amp_core.mos("i1n",'n','qb','h','0','0', 2.0, 0.5)
    s += amp_core.mos("i2p",'p','q','qb','vdda','vdda', 4.0, 0.5) + amp_core.mos("i2n",'n','q','qb','0','0', 2.0, 0.5)
    return s
