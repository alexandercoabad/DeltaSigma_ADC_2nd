"""(Copied from the 1.8 V project, DEVSET default changed to 1v8.) Inverter-amplifier core netlist generator (ngspice, SkyWater sky130 models): device emitter, self-biased inverter and switch cells. Derived by script from the Tiny Tapeout SKY 25a inverter amplifier (Abad and Sta Rita, cited as v1 in the entry README; selectable-gain network not used) as modified for Chipalooza #4; used here for the modulator integrator amplifier and switches."""
import numpy as np
import os as _os0
DEVSET = _os0.environ.get('DEVSET','1v8')            # '5v0': thick-oxide g5v0d10v5 devices (3.3 V tile); '1v8': core 01v8 devices, 1.8 V supply, no level shifters
DEV = 'g5v0d10v5' if DEVSET=='5v0' else '01v8'
VDD0 = 3.3 if DEVSET=='5v0' else 1.8
LMIN = 0.5 if DEVSET=='5v0' else 0.15
RF = 100e3          # fixed feedback resistor
import os as _os
_K = float(_os.environ.get('OTA_SCALE', 0.5))      # width factor on the Chipalooza-size core (WN 32, WP 128, header 300, footer 100 um): 0.5 = the half-size OTA of this tile; OTA_SCALE=1 reproduces the earlier full-size tile and the sizing study (docs/OTA_SIZING.md)
if DEVSET == '5v0':
    L, WN, WP = float(_os.environ.get('OTA_L', 2.0)), 32.0*_K, 128.0*_K      # core inverter (thick-oxide 3.3 V devices)
else:                                                                      # 1.8 V core devices (sizes set by the 1.8 V sizing study, docs/SIZING_1V8.md)
    L = float(_os.environ.get('OTA_L', 0.5)); WN = float(_os.environ.get('OTA_WN', 20.0)); WP = float(_os.environ.get('OTA_WP', 20.0))
TG_WN, TG_WP, TG_L = (8.0, 24.0, 0.5) if DEVSET=='5v0' else (2.0, 6.0, 0.15)   # transmission gates
TG_BASE_WN, TG_BASE_WP = float(_os.environ.get('TG_WN', 0.5)), float(_os.environ.get('TG_WP', 1.5))   # 1.8 V: switch base size, scaled by tg_scale in dsm1.py
HDR_W, FTR_W = (300.0*_K, 100.0*_K) if DEVSET=='5v0' else (float(_os.environ.get('OTA_HDR', 60.0)), float(_os.environ.get('OTA_FTR', 20.0)))           # enable header (pfet) / footer (nfet)
RES_W = 5.73                          # xhigh_po wide resistor model (same family as v1)
LPC = [0.0, 1e-12, 4e-12, 16e-12]     # Cf bank (across Rf) -> 4 settings (LP)
HPC = [None, 10e-12, 30e-12, 50e-12] # Cc bank: None = off, external cap on CEXT
GAIN_TARGETS_DB = [11.5, 13.5, 15.5, 17.5, 19.5, 21.5, 23.5, 25.5]   # 8 codes, 2 dB steps
import re as _re
_CORE_RE = _re.compile(r'^(rp|rn|p[12][pn]|n[12][pn]|cp[12][pn]|cn[12][pn])$')
OTA_PLVT = int(_os.environ.get('OTA_PLVT', 0)); OTA_NLVT = int(_os.environ.get('OTA_NLVT', 0))
def split(W,wmax=16.0):
    n=int(np.ceil(W/wmax-1e-9)); return W/n, n
def mos(name,kind,d,g,s_,b,W,l,wmax=16.0):
    """emit parallel copies (this PDK model ignores mult)"""
    w,n=split(W,wmax); mod='nfet' if kind=='n' else 'pfet'
    l=max(float(l),LMIN)      # 28 Dec: thick-oxide devices (DEVSET=5v0) have a 0.5 um minimum length; no change for 01v8 (LMIN 0.15)
    sfx = DEV + ('_lvt' if _CORE_RE.match(name) and ((kind == 'p' and OTA_PLVT) or (kind == 'n' and OTA_NLVT)) else '')   # 27 Dec: OTA_PLVT / OTA_NLVT = 1 puts the CORE inverter devices (OTA, vcm replica, CMFB inverters; not headers, switches or latch) on the low-threshold models
    return ''.join(f"X{name}_{i} {d} {g} {s_} {b} sky130_fd_pr__{mod}_{sfx} w={w:.4f} l={l} nf=1\n" for i in range(n))
def rl(R): return R/2000.0*RES_W     # resistor length in um for res_xhigh_po_5p73 (2 kohm/sq nominal)
IDEAL_RES=False   # noise runs: sky130 poly-R model has no thermal noise in ngspice -> use ideal R
def res(name,a,b,R):
    if IDEAL_RES: return f"R{name} {a} {b} {R:.6g}\n"
    return f"X{name} {a} {b} 0 sky130_fd_pr__res_xhigh_po_5p73 w={RES_W} l={rl(R):.4f}\n"
def tg(name,a,b,en,enb,vdd_node='vdda'):
    return (f"Xtn{name} {a} {en} {b} 0 sky130_fd_pr__nfet_{DEV} w={TG_WN} l={TG_L} nf=1\n"
            f"Xtp{name} {a} {enb} {b} {vdd_node} sky130_fd_pr__pfet_{DEV} w={TG_WP} l={TG_L} nf=1\n")
def netlist(Rin, code, vdd=3.3, cc=1e-6, lp=0, en=1, load=True, ain='dc 0 ac 1', extra='', tgs=True, core_wn=None, core_wp=None, core_l=None):
    """Rin: list of 8 branch resistors (series with TG). code: 0..7 selected branch.
    cc: coupling cap (F); lp: index into LPC"""
    wn=core_wn or WN; wp=core_wp or WP; l=core_l or L
    s=f"Vdda vdda 0 {vdd}\n"
    s+=f"Ven en 0 {3.3 if en else 0}\nVenb enb 0 {0 if en else 3.3}\n"
    s+=f"Vin in 0 {ain}\n"
    s+=f"Cc in a {cc}\n"
    for k,R in enumerate(Rin):
        on=(k==code)
        s+=f"Vs{k} s{k} 0 {vdd if on else 0}\nVsb{k} sb{k} 0 {0 if on else vdd}\n"
        s+=res(f"rin{k}",'a',f"b{k}",R)
        s+=tg(f"g{k}",f"b{k}",'g',f"s{k}",f"sb{k}")
    s+=res("rf",'g','out',RF)
    if LPC[lp]>0:
        s+=f"Cf g out {LPC[lp]}\n"
    # core with header / footer
    s+=mos("hp",'p','vcp','enb','vdda','vdda',HDR_W,0.5)
    s+=mos("p",'p','out','g','vcp','vcp',wp,l)
    s+=mos("n",'n','out','g','vcn','0',wn,l)
    s+=mos("hn",'n','vcn','en','0','0',FTR_W,0.5)
    s+=f"Xpd out enb 0 0 sky130_fd_pr__nfet_{DEV} w=5 l={LMIN} nf=1\n"
    if load=='dc_gnd': s+="Rload out 0 100k\nCload out 0 20p\n"
    elif load: s+=f"Vmid vmid 0 {vdd/2}\nRload out vmid 100k\nCload out 0 20p\n"   # load returned to mid-supply (== AC-coupled load)
    s+=extra
    return s
