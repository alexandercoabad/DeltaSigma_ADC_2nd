"""Small-signal gain (1 kHz) of one OTA stage, self-biased by a 10 GOhm leak, current-source (pp=0) vs push-pull (pp=cc pF).
usage: SKY130PR=.. OTA_L=1.0 OTA_WN=80 python3 pp_ac.py corner temp vdd ref_r cc_pF"""
import os,sys
os.environ.setdefault('DEVSET','1v8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'common'))
import numpy as np, amp_core, simlib
corner,temp,vdd,ref_r,cc=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])*1e-12
m=amp_core.mos; ib=40e-6; R=8.0; cwp=40.0; cl=1.0
s=f"Vdda vdda 0 {vdd}\n"+m("bpref",'p','vbp','vbp','vdda','vdda',cwp/R,cl)
s+=(f"Rref vdda rfn {ref_r}\n"+m("rfd",'n','rfn','rfn','0','0',10.0,2.0)+m("rfo",'n','vbp','rfn','0','0',10.0,2.0)) if ref_r else f"Ibp vbp 0 {ib/R}\n"
s+=m("cd",'n','out','g','0','0',amp_core.WN,amp_core.L)
if cc: s+=m("cl",'p','out','gp','vdda','vdda',cwp,cl)+f"Ccc g gp {cc}\nRgp gp vbp 1e10\n"
else: s+=m("cl",'p','out','vbp','vdda','vdda',cwp,cl)
s+="Rleak out g 1e10\nCin g sig 1u\nVs sig 0 0 ac 1\nCl out 0 1p\n.control\nsave all\nop\nprint v(out) v(g) v(gp) i(Vdda)\nac dec 5 10 1e5\nwrdata OUT mag(v(out))\nquit\n.endc\n"
a,so=simlib.run(s,corner=corner,temp=temp,tag='ppac')
f=a[:,0]; g=a[:,1]; j=np.argmin(abs(f-1e3))
import re
print(corner,temp,vdd,'ref_r',ref_r,'cc',cc*1e12,'gain@1k %.0f'%g[j],' gain@100 Hz %.0f'%g[np.argmin(abs(f-100))], 'gain@10k %.0f'%g[np.argmin(abs(f-1e4))])
print([l for l in (so or '').split('\n') if 'v(out)' in l or 'v(g)' in l or 'i(vdda)' in l][:4])
