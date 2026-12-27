"""Static operating point of the vcm replica (= 1/4 of the OTA core, the same stack: header, PMOS, NMOS, footer, gates tied to the drain node) in ngspice, for sizing variants and corners (27 Dec 2026).
Output: vcm and 4 x the replica current, which is the quiescent current of one OTA. Usage: python3 sim/ota_replica_dc.py [corner:temp:vdd ...]   default: the six corners below. Needs SKY130PR and ngspice.
It is a DC operating point only: it says nothing about gain, linearity or settling; those need the loop runs."""
import os,sys,itertools
assert os.environ.get('SKY130PR'), 'set SKY130PR'
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common')); sys.path.insert(0,HERE)
import amp_core, simlib, numpy as np
def rep(corner,temp,vdd,wp,wn,l,hdr,ftr,dev='01v8',lvtn=False,lvtp=False):
    k=4.0
    def m(name,kind,d,g,s,b,W,L,lvt):
        mod=('nfet' if kind=='n' else 'pfet')+'_01v8'+('_lvt' if lvt else '')
        w,n=amp_core.split(W/1.0)
        return ''.join(f"X{name}_{i} {d} {g} {s} {b} sky130_fd_pr__{mod} w={w:.4f} l={L} nf=1\n" for i in range(n))
    R=os.environ["SKY130PR"]; inc="".join(f'.include "{R}/cells/{d}/sky130_fd_pr__{d}__{corner}.corner.spice"\n.include "{R}/cells/{d}/sky130_fd_pr__{d}__mismatch.corner.spice"\n' for d in ("nfet_01v8_lvt","pfet_01v8_lvt")) if (lvtn or lvtp) else ""
    b=inc+f"Vdda vdda 0 {vdd}\n"+m("rhp",'p','rcp','0','vdda','vdda',hdr/k,0.5,False)+m("rp",'p','vcm','vcm','rcp','rcp',wp/k,l,lvtp)+m("rn",'n','vcm','vcm','rcn','0',wn/k,l,lvtn)+m("rhn",'n','rcn','vdda','0','0',ftr/k,0.5,False)
    b+="\n.control\nop\nprint v(vcm) i(Vdda)\nwrdata OUT v(vcm) i(Vdda)\n.endc\n"
    a,so=simlib.run(b,corner=corner,temp=temp,tag='rep',timeout=100)
    return a

CASES = (('ss',-40,1.62),('ss',125,1.62),('tt',27,1.8),('tt',125,1.8),('ff',-40,1.98),('ff',125,1.98))
if len(sys.argv) > 1: CASES = tuple((a.split(':')[0], float(a.split(':')[1]), float(a.split(':')[2])) for a in sys.argv[1:])
VAR = (('base WP 80 / WN 80, header 60 / footer 20',dict(wp=80,wn=80,l=1.0,hdr=60,ftr=20)),('header 240 / footer 80',dict(wp=80,wn=80,l=1.0,hdr=240,ftr=80)),
       ('WP 240',dict(wp=240,wn=80,l=1.0,hdr=60,ftr=20)),('WP 240 WN 160, header 240',dict(wp=240,wn=160,l=1.0,hdr=240,ftr=80)),('L 0.5',dict(wp=80,wn=80,l=0.5,hdr=60,ftr=20)),
       ('P-lvt 20 / N 80',dict(wp=20,wn=80,l=1.0,hdr=60,ftr=20,lvtp=True)),('P-lvt 80 / N 80',dict(wp=80,wn=80,l=1.0,hdr=60,ftr=20,lvtp=True)),
       ('P-lvt 10 / N-lvt 10',dict(wp=10,wn=10,l=1.0,hdr=60,ftr=20,lvtp=True,lvtn=True)),('P-lvt 20 / N-lvt 20',dict(wp=20,wn=20,l=1.0,hdr=60,ftr=20,lvtp=True,lvtn=True)),('P-lvt 40 / N-lvt 40',dict(wp=40,wn=40,l=1.0,hdr=60,ftr=20,lvtp=True,lvtn=True)))
print("| variant | " + " | ".join(f"{c}/{int(t)} C/{v} V" for c,t,v in CASES) + " |\n|---|" + "---|"*len(CASES))
for lab,kw in VAR:
    row=[]
    for c,t,v in CASES:
        try: a=np.atleast_2d(rep(c,t,v,**kw)); row.append(f"{abs(a[0,-1])*4e6:.1f} uA, {a[0,1]:.2f} V")
        except Exception as e: row.append("error")
    print(f"| {lab} | " + " | ".join(row) + " |", flush=True)
