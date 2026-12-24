"""2nd-order 1-bit switched-capacitor delta-sigma modulator, Sky130 core (01v8) devices, 1.8 V, ngspice.
Two integrators on the self-biased inverter OTA of the 1.8 V project (20/20 um, L 0.5 um, header 60 / footer 20 um), transmission-gate switches,
a vcm replica, a 1-bit DAC mux. Same topology and timing as the first-order loop (1.8 V repo dsm1/sim/dsm1.py), twice:
  x1[n+1] = x1[n] + a1 (u[n]  - b[n]),   x2[n+1] = x2[n] + a2 (x1[n] - b[n]),   b[n] = sgn(x2[n])   (all in units of Vref; a = Cs/Ci)
Integrator 2 samples the output of integrator 1 in phi1, so it sees the old x1 (delaying), as in model/dsm2_behav.py.
TRANSISTOR LEVEL: both OTAs (core + header/footer), the vcm replica, every switch, the DAC mux, the bit latch switch and buffers.
IDEAL / BEHAVIOURAL (declared): clock phases (PULSE sources) in the default run, comparator decision (tanh of out2 - vcm), Vin and +-Vref sources
(referenced to the replica vcm), capacitors (no parasitics), 10 GOhm leak resistors from each OTA output to its input (stand-in for a pseudo-resistor).
Not modelled: thermal / kT/C noise (ngspice transient has none), layout parasitics, mismatch."""
import os, sys
os.environ.setdefault('DEVSET', '1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'common'))
import amp_core

def phases(T, vdd, a_end=0.44, b_end=0.47, p2_start=0.52):
    tr = T/400
    def pul(name, a, b, hi=vdd, lo=0.0):
        td, pw = a*T, (b-a)*T - tr
        return f"V{name} {name} 0 PULSE({lo} {hi} {td:.6g} {tr:.3g} {tr:.3g} {pw:.6g} {T:.6g})\n"
    s  = pul('p1a', 0.02, a_end) + pul('p1', 0.02, b_end) + pul('p2', p2_start, 0.97) + pul('pl', 0.10, 0.20)
    s += pul('p1ab', 0.02, a_end, hi=0, lo=vdd) + pul('p1b', 0.02, b_end, hi=0, lo=vdd)
    s += pul('p2b', p2_start, 0.97, hi=0, lo=vdd) + pul('plb', 0.10, 0.20, hi=0, lo=vdd)
    return s

def netlist(fclk=1.024e6, vdd=1.8, cs1=3.5e-12, ci1=10e-12, cs2=2e-12, ci2=4e-12, rleak=1e10, vref=0.4, vin_amp=0.2, fin=375.0,
            comp_gain=30000.0, tg_scale=2.0, vin_levels=None, hold_cycles=1024, ota_scale2=1.0, ideal_sw=0.0, ideal_ota=0.0, cvcm=0.0, real_latch=0.0, lat_vos=0.0, a_end=0.44, b_end=0.47, p2_start=0.52):
    # DEBUG options: ideal_sw = Ron in ohm of ideal voltage-controlled switches replacing every transmission gate (0 = real TGs);
    # ideal_ota = gain of an ideal inverting amplifier around vcm (soft limit +-0.9 V) replacing both OTAs (0 = real inverter OTAs)
    T = 1.0/fclk
    def tg(name, a, b, en, enb, sc=None):
        if ideal_sw and not any(name.startswith(r) for r in os.environ.get('REALSW', '').split(',') if r):   # REALSW=sin,st1,... keeps those switch groups as real TGs (bisection)
            return f"S{name} {a} {b} {en} 0 swm{name}\n.model swm{name} sw vt={vdd/2} vh=0.05 ron={ideal_sw} roff=1e13\n"
        sc = tg_scale if sc is None else sc
        for kv in os.environ.get('TGSCALES', '').split(','):      # per-switch width override, e.g. TGSCALES=sin=4,st2=2 (prefix match on the switch name)
            if '=' in kv and name.startswith(kv.split('=')[0]): sc = float(kv.split('=')[1])
        amp_core.TG_WN, amp_core.TG_WP = amp_core.TG_BASE_WN*sc, amp_core.TG_BASE_WP*sc
        return amp_core.tg(name, a, b, en, enb)
    s = f"Vdda vdda 0 {vdd}\n" + phases(T, vdd, a_end, b_end, p2_start)
    if cvcm: s += f"Cvcm vcm 0 {cvcm}\n"        # decoupling capacitor on the common-mode node
    k = 4.0                                                          # vcm replica = 1/4 of the OTA
    s += amp_core.mos("rhp",'p','rcp','0','vdda','vdda', amp_core.HDR_W/k, 0.5)
    s += amp_core.mos("rp", 'p','vcm','vcm','rcp','rcp', amp_core.WP/k, amp_core.L)
    s += amp_core.mos("rn", 'n','vcm','vcm','rcn','0',   amp_core.WN/k, amp_core.L)
    s += amp_core.mos("rhn",'n','rcn','vdda','0','0',    amp_core.FTR_W/k, 0.5)
    for i, (cs, ci, vin_node, sc) in enumerate(((cs1, ci1, 'vin', 1.0), (cs2, ci2, 'out1', ota_scale2)), start=1):
        g, out, t, b = f"g{i}", f"out{i}", f"t{i}", f"b{i}"
        if ideal_ota:
            s += f"Bota{i} {out} 0 V = v(vcm) - 0.9*tanh({ideal_ota}*(v({g})-v(vcm))/0.9)\n"
        else:
            s += amp_core.mos(f"hp{i}",'p',f"vcp{i}",'0','vdda','vdda', amp_core.HDR_W*sc, 0.5)
            s += amp_core.mos(f"p{i}", 'p',out,g,f"vcp{i}",f"vcp{i}", amp_core.WP*sc, amp_core.L)
            s += amp_core.mos(f"n{i}", 'n',out,g,f"vcn{i}",'0',      amp_core.WN*sc, amp_core.L)
            s += amp_core.mos(f"hn{i}",'n',f"vcn{i}",'vdda','0','0', amp_core.FTR_W*sc, 0.5)
        s += f"Cs{i} {t} {b} {cs}\nCi{i} {g} {out} {ci}\nRleak{i} {out} {g} {rleak}\n"
        s += tg(f"sin{i}", vin_node, b, "p1", "p1b")
        s += tg(f"st1{i}", "vcm", t, "p1a", "p1ab")
        s += tg(f"sb2{i}", "dac", b, "p2", "p2b")
        s += tg(f"st2{i}", t, g, "p2", "p2b")
    s += tg("dp","vrp","dac","q","qb") + tg("dn","vrn","dac","qb","q")
    if vin_levels is not None:
        H = hold_cycles/fclk; pts = ",".join(f"{j*H:.9g},{l:.6f},{(j+1)*H-2e-9:.9g},{l:.6f}" for j, l in enumerate(vin_levels))
        s += f"Bvin vin 0 V = v(vcm) + pwl(time,{pts})\n"
    else:
        s += f"Bvin vin 0 V = v(vcm) + {vin_amp}*sin(2*3.14159265358979*{fin}*time)\n"
    s += f"Bvrp vrp 0 V = v(vcm) + {vref}\nBvrn vrn 0 V = v(vcm) - {vref}\n"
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
