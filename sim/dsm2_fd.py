"""2nd-order 1-bit SC delta-sigma modulator, PSEUDO-DIFFERENTIAL / FULLY DIFFERENTIAL version of dsm2_sc.py (28 Dec exploration).
Two copies ('p' and 'n') of the single-ended loop on the same inverter OTAs, driven with +vin and -vin; the DAC feeds back +Vref/-Vref with opposite polarity on the two sides;
the decision is out2p versus out2n (StrongARM latch: gate of l2 on out2n instead of vcm). One vcm replica and one 50 pF vcm capacitor are shared.
Common mode: with cmfb = 0 each inverter keeps only its own 10 GOhm leak, which does NOT control the loop's common mode (the sum of the two sides integrates offsets and charge injection with no restoring force: the first run of 28 Dec gave 52.7 dB for this reason, to be confirmed). cmfb = gm (S) adds a behavioural CMFB, current gm*(CM(out_p,out_n) - vcm) drained from both outputs of each integrator.
Differential signal = out_p - out_n.  Options on top of dsm2_sc: mm_cs (relative Cs mismatch of the n side, both integrators), mm_ota (relative width mismatch of the n-side OTA cores), mm_vref (relative Vref mismatch of the n side).
Noise: nfac as in dsm2_sc but independent on both sides (seed offsets differ). Real CMFB: cmfb_w (um width of the inverter pair per integrator output; 0 = none), cm_rs (sense resistors, ohm), cm_c (sense node capacitance). Not modelled: other CMFB, mismatch other than the three above, 1/f noise, layout parasitics."""
import os, sys
os.environ.setdefault('DEVSET', '1v8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'common'))
import amp_core
from dsm2_sc import phases

def netlist(fclk=1.024e6, vdd=1.8, cs1=3.5e-12, ci1=10e-12, cs2=2e-12, ci2=4e-12, rleak=1e10, vref=0.4, vin_amp=0.2, fin=375.0,
            comp_gain=30000.0, tg_scale=2.0, ota_scale2=1.0, cvcm=0.0, real_latch=0.0, lat_vos=0.0, a_end=0.44, b_end=0.47, p2_start=0.52,
            nfac=0.0, sref=0.0, gboost=0.0, seed=1, ncyc=0, temp_k=300.0, mm_cs=0.0, mm_ota=0.0, mm_vref=0.0, cmfb=0.0, hold_cycles=1024, vin_levels=None, cmfb_w=0.0, cm_rs=5e6, cm_c=20e-15, cm_vn=0.0, cm_vnc=0.0, ota_cs=0.0, cs_wp=40.0, cs_l=1.0, cs_ratio=8.0, ref_r=0.0, pp_cc=0.0, ref_w=10.0, ref_l=2.0):
    T = 1.0/fclk; KB = 1.380649e-23
    def held(name, n1, n0, rms, sd):
        import numpy as _np
        v = _np.random.default_rng(sd).normal(0.0, rms, int(ncyc) + 2)
        pts = [f"{k*T:.9g} {v[k]:.9e} {(k+1)*T-3e-9:.9g} {v[k]:.9e}" for k in range(len(v))]
        out = f"V{name} {n1} {n0} PWL(\n"
        for i in range(0, len(pts), 4): out += "+ " + " ".join(pts[i:i+4]) + "\n"
        return out + "+ )\n"
    def tg(name, a, b, en, enb):
        amp_core.TG_WN, amp_core.TG_WP = amp_core.TG_BASE_WN*tg_scale, amp_core.TG_BASE_WP*tg_scale
        return amp_core.tg(name, a, b, en, enb)
    m = amp_core.mos
    s = f"Vdda vdda 0 {vdd}\n" + phases(T, vdd, a_end, b_end, p2_start, gboost)
    if cvcm: s += f"Cvcm vcm 0 {cvcm}\n"
    k = 4.0                                                      # vcm replica = 1/4 of the OTA
    def cs_cell(nm, out_, g_, sc_):
        """28 Dec: OTA of a NEW TOPOLOGY (ota_cs > 0): NMOS common-source driver (gate g_, source on ground, W = WN x sc_) loaded by a PMOS CURRENT-SOURCE (gate vbp, W = cs_wp x sc_, L = cs_l). The stack is Vds(N) + Vsd(P), not Vgs(N) + Vsg(P): it does not need the sum of the two thresholds inside the supply.
        The current is set by the mirror (ideal reference current, see below), not by the thresholds."""
        if pp_cc:   # PUSH-PULL (pp_cc > 0, farads per unit scale): the PMOS gate follows the NMOS gate through a coupling capacitor and is biased by the mirror node vbp through a 10 GOhm leak, so the PMOS carries the MIRROR-SET current at DC and adds its gm to the NMOS gm for the signal (gain gm_n + alpha*gm_p, symmetric swing like the inverter) without needing Vgs(N) + Vsg(P) inside the supply.
            gp = f"gp{nm}"
            return m(f"cl{nm}",'p',out_,gp,'vdda','vdda', cs_wp*sc_, cs_l) + m(f"cd{nm}",'n',out_,g_,'0','0', amp_core.WN*sc_, amp_core.L) + f"Ccc{nm} {g_} {gp} {pp_cc*sc_}\nRgp{nm} {gp} vbp 1e10\n"
        return m(f"cl{nm}",'p',out_,'vbp','vdda','vdda', cs_wp*sc_, cs_l) + m(f"cd{nm}",'n',out_,g_,'0','0', amp_core.WN*sc_, amp_core.L)
    if ota_cs:
        # bias: diode-connected PMOS (1/cs_ratio of the load) fed by an IDEAL current sink of ota_cs/cs_ratio (a stand-in for a reference current; area and noise of the reference are not modelled)
        s += m("bpref",'p','vbp','vbp','vdda','vdda', cs_wp/cs_ratio, cs_l)
        if ref_r:   # REAL reference (not an ideal sink): resistor ref_r from vdda into a diode-connected NMOS (ref_w/ref_l), mirrored 1:1 to pull the diode PMOS. I = (Vdd - Vgs)/ref_r: the threshold enters only as a fraction of (Vdd - Vgs); NOT supply-independent.
            s += f"Rref vdda rfn {ref_r}\n" + m("rfd",'n','rfn','rfn','0','0', ref_w, ref_l) + m("rfo",'n','vbp','rfn','0','0', ref_w, ref_l)
        else: s += f"Ibp vbp 0 {ota_cs/cs_ratio:.6g}\n"
        # vcm replica: 1/4 of the OTA (diode-connected NMOS, the same current density): vcm = the gate voltage at which the OTA stage carries its current
        s += m("rlp",'p','vcm','vbp','vdda','vdda', cs_wp/k, cs_l) + m("rn",'n','vcm','vcm','0','0', amp_core.WN/k, amp_core.L)
    else:
        s += m("rhp",'p','rcp','0','vdda','vdda', amp_core.HDR_W/k, 0.5) + m("rp",'p','vcm','vcm','rcp','rcp', amp_core.WP/k, amp_core.L)
        s += m("rn",'n','vcm','vcm','rcn','0', amp_core.WN/k, amp_core.L) + m("rhn",'n','rcn','vdda','0','0', amp_core.FTR_W/k, 0.5)
    vnr = " + v(nzr)" if sref else ""; vnrm = " - v(nzr)" if sref else ""
    if sref: s += held("nzr", "nzr", "0", sref, 1000*int(seed)+3)
    s += f"Bvrp vrp 0 V = v(vcm) + {vref}{vnr}\nBvrn vrn 0 V = v(vcm) - {vref}{vnrm}\n"
    for sd, sg in (('p', +1), ('n', -1)):
        f = 1.0 + (mm_cs if sd == 'n' else 0.0); fo = 1.0 + (mm_ota if sd == 'n' else 0.0)
        vr = (1.0 + mm_vref) if sd == 'n' else 1.0
        if sd == 'n' and (mm_vref):
            s += f"Bvrp{sd} vrp{sd} 0 V = v(vcm) + {vref*vr}{vnr}\nBvrn{sd} vrn{sd} 0 V = v(vcm) - {vref*vr}{vnrm}\n"; rp, rn = f"vrp{sd}", f"vrn{sd}"
        else: rp, rn = 'vrp', 'vrn'
        for i, (cs, ci, vin_node, sc) in enumerate(((cs1, ci1, f'vin{sd}', 1.0), (cs2, ci2, f'out1{sd}', ota_scale2)), start=1):
            g, out, t, b = f"g{i}{sd}", f"out{i}{sd}", f"t{i}{sd}", f"b{i}{sd}"
            sc = sc*fo
            if ota_cs: s += cs_cell(f"o{i}{sd}", out, g, sc)
            else:
                s += m(f"hp{i}{sd}",'p',f"vcp{i}{sd}",'0','vdda','vdda', amp_core.HDR_W*sc, 0.5) + m(f"p{i}{sd}",'p',out,g,f"vcp{i}{sd}",f"vcp{i}{sd}", amp_core.WP*sc, amp_core.L)
                s += m(f"n{i}{sd}",'n',out,g,f"vcn{i}{sd}",'0', amp_core.WN*sc, amp_core.L) + m(f"hn{i}{sd}",'n',f"vcn{i}{sd}",'vdda','0','0', amp_core.FTR_W*sc, 0.5)
            if cmfb and sd == 'p':   # BEHAVIOURAL common-mode feedback (declared): current gm*(CM(out_p,out_n) - vcm) drained from BOTH outputs, so the loop's common mode is restored and the differential signal is untouched
                s += f"Bcm{i}p out{i}p 0 I = {cmfb}*((v(out{i}p)+v(out{i}n))/2 - v(vcm))\nBcm{i}n out{i}n 0 I = {cmfb}*((v(out{i}p)+v(out{i}n))/2 - v(vcm))\n"
            if cmfb_w and sd == 'p':   # REAL common-mode feedback (circuit, not a stand-in): sense the output common mode with two cm_rs resistors, drive a self-biased inverter (a copy of the vcm replica geometry, width cmfb_w um) from the sensed node into EACH output.
                # Its trip point equals the vcm replica's, so the common mode settles at about vcm; for the differential signal the sense node is a virtual ground and the inverters only add their output conductance.
                sc_c = cmfb_w/amp_core.WP; cmn = f"cm{i}"
                s += f"Rcmp{i} out{i}p {cmn} {cm_rs}\nRcmn{i} out{i}n {cmn} {cm_rs}\nCcm{i} {cmn} 0 {cm_c}\n"
                # 27 Dec noise stand-ins (ngspice transient has no MOS noise): cm_vnc = rms (V) of a noise voltage COMMON to both inverter gates of this integrator (the kT/C of the sense node is sqrt(kT/cm_c) = 0.45 mV at 20 fF),
                # cm_vn = rms (V) of an independent noise voltage at EACH inverter gate (the inverter's input-referred noise); one Gaussian value per clock, held through the cycle, as kT/C elsewhere. They are sensitivity sources, not a noise model of the circuit.
                if cm_vnc: s += held(f"nzcc{i}", f"nzcc{i}", "0", cm_vnc, 1000*int(seed)+40+i)
                for sx in ('p', 'n'):
                    o_ = f"out{i}{sx}"; gn = cmn
                    if cm_vn or cm_vnc:
                        gn = f"cg{i}{sx}"
                        if cm_vn: s += held(f"nzc{i}{sx}", f"nzc{i}{sx}", "0", cm_vn, 1000*int(seed)+50+2*i+(0 if sx == 'p' else 1))
                        s += f"Bcg{i}{sx} {gn} 0 V = v({cmn})" + (f" + v(nzcc{i})" if cm_vnc else "") + (f" + v(nzc{i}{sx})" if cm_vn else "") + "\n"
                    if ota_cs: s += cs_cell(f"c{i}{sx}", o_, gn, sc_c)
                    else:
                        s += m(f"chp{i}{sx}",'p',f"cvp{i}{sx}",'0','vdda','vdda', amp_core.HDR_W*sc_c, 0.5) + m(f"cp{i}{sx}",'p',o_,gn,f"cvp{i}{sx}",f"cvp{i}{sx}", amp_core.WP*sc_c, amp_core.L)
                        s += m(f"cn{i}{sx}",'n',o_,gn,f"cvn{i}{sx}",'0', amp_core.WN*sc_c, amp_core.L) + m(f"chn{i}{sx}",'n',f"cvn{i}{sx}",'vdda','0','0', amp_core.FTR_W*sc_c, 0.5)
            s += f"Cs{i}{sd} {t} {b} {cs*f}\nCi{i}{sd} {g} {out} {ci}\nRleak{i}{sd} {out} {g} {rleak}\n"
            s += tg(f"sin{i}{sd}", vin_node, b, "p1", "p1b") + tg(f"st1{i}{sd}", "vcm", t, "p1a", "p1ab")
            s += tg(f"sb2{i}{sd}", f"dac{sd}", b, "p2", "p2b") + tg(f"st2{i}{sd}", t, g, "p2", "p2b")
        qa, qb_ = ("q", "qb") if sd == 'p' else ("qb", "q")
        s += tg(f"dp{sd}", rp, f"dac{sd}", qa, qb_) + tg(f"dn{sd}", rn, f"dac{sd}", qb_, qa)
        vn1 = f" + v(nz1{sd})" if nfac else ""
        if nfac:
            s += held(f"nz1{sd}", f"nz1{sd}", "0", (nfac*KB*temp_k/cs1)**0.5, 1000*int(seed)+(1 if sd == 'p' else 11))
            s += held(f"nz2{sd}", f"in2{sd}", f"out1{sd}", (nfac*KB*temp_k/cs2)**0.5, 1000*int(seed)+(2 if sd == 'p' else 12))
        if nfac:   # integrator 2 samples through the noise source
            s = s.replace(tg(f"sin2{sd}", f"out1{sd}", f"b2{sd}", "p1", "p1b"), tg(f"sin2{sd}", f"in2{sd}", f"b2{sd}", "p1", "p1b"))
        if vin_levels is not None:
            H = hold_cycles/fclk; pts = ",".join(f"{j*H:.9g},{l:.6f},{(j+1)*H-2e-9:.9g},{l:.6f}" for j, l in enumerate(vin_levels))
            s += f"Bvin{sd} vin{sd} 0 V = v(vcm) + {sg}*pwl(time,{pts})\n"
        else:
            s += f"Bvin{sd} vin{sd} 0 V = v(vcm) + {sg}*{vin_amp}*sin(2*3.14159265358979*{fin}*time){vn1}\n"
    if sref:
        pass
    if real_latch:
        s += (f"Vlos cin out2p {lat_vos}\n" if lat_vos else "Rlos cin out2p 1\n") + "Rlon cref out2n 1\n"
        s += m("lt",'n','ltail','pl','0','0',4.0,0.15) + m("l1",'n','lx1','cin','ltail','0',4.0,0.3) + m("l2",'n','lx2','cref','ltail','0',4.0,0.3)
        s += m("l3",'n','lp','ln','lx1','0',2.0,0.15) + m("l4",'n','ln','lp','lx2','0',2.0,0.15)
        s += m("l5",'p','lp','ln','vdda','vdda',2.0,0.15) + m("l6",'p','ln','lp','vdda','vdda',2.0,0.15)
        for nm, nd in (("l7","lp"),("l8","ln"),("l9","lx1"),("l10","lx2")): s += m(nm,'p',nd,'pl','vdda','vdda',1.0,0.15)
        s += "Clp lp 0 5f\nCln ln 0 5f\n"
        for out, a, b, tag in (("sq","lp","sqb","s1"),("sqb","ln","sq","s2")):
            s += m(tag+"pa",'p',out,a,'vdda','vdda',2.0,0.15) + m(tag+"pb",'p',out,b,'vdda','vdda',2.0,0.15)
            s += m(tag+"na",'n',out,a,f"{tag}m",'0',2.0,0.15) + m(tag+"nb",'n',f"{tag}m",b,'0','0',2.0,0.15)
        s += "Bh h 0 V = v(sq)\n"
        s += m("i1p",'p','qb','sq','vdda','vdda',4.0,0.5) + m("i1n",'n','qb','sq','0','0',2.0,0.5)
        s += m("i2p",'p','q','qb','vdda','vdda',4.0,0.5) + m("i2n",'n','q','qb','0','0',2.0,0.5)
        return s
    s += f"Bcmp cmp 0 V = {vdd}/2*(1+tanh({comp_gain}*(v(out2p)-v(out2n))))\n" + tg("lat","cmp","h","pl","plb") + "Ch h 0 50f\n"
    s += m("i1p",'p','qb','h','vdda','vdda',4.0,0.5) + m("i1n",'n','qb','h','0','0',2.0,0.5) + m("i2p",'p','q','qb','vdda','vdda',4.0,0.5) + m("i2n",'n','q','qb','0','0',2.0,0.5)
    return s
