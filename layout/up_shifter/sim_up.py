import os,sys,re
sys.path.insert(0,'/home/claude/cs/work/sim/common'); sys.path.insert(0,'/home/claude/cs/work/sim')
os.environ.setdefault('DEVSET','5v0')
import numpy as np, simlib
WN,WP=sys.argv[1],sys.argv[2]
sub=open('up_sch.spice').read().replace('WNV',WN).replace('WPV',WP)
rows=[]
for c,t,vl,vh in [('ss',-40,1.62,2.97),('ss',125,1.62,2.97),('tt',27,1.8,3.3),('ff',-40,1.98,3.63),('ff',125,1.98,3.63),('ss',-40,1.62,3.63),('ff',-40,1.62,3.63),('ss',-40,1.98,2.97)]:
    tr=1e-9
    s=sub+f"Vl vddl 0 {vl}\nVh vddh 0 {vh}\nVin in 0 pulse(0 {vl} 100n {tr} {tr} 400n 1u)\nX1 in out outb vddl vddh 0 lvl_up\nCo out 0 50f\nCob outb 0 50f\nVq q 0 0\n.control\ntran 0.2n 2u\nwrdata OUT time v(in) v(out) v(outb)\nquit\n.endc\n"
    try: a,_=simlib.run(s,corner=c,temp=t,tag='up')
    except Exception as e: rows.append((c,t,vl,vh,'FAIL',str(e)[-200:])); continue
    tm,vi,vo,vb=a[:,0],a[:,3],a[:,5],a[:,7]
    def cross(x,v,lo,hi,thr,rise):
        k=(tm>lo)&(tm<hi); xs=x[k];ts=tm[k]
        idx=np.where((xs[:-1]<thr)&(xs[1:]>=thr) if rise else (xs[:-1]>thr)&(xs[1:]<=thr))[0]
        return ts[idx[0]] if len(idx) else np.nan
    tin_r=cross(vi,0,90e-9,200e-9,vl/2,True); tin_f=cross(vi,0,495e-9,700e-9,vl/2,False)
    tr_=cross(vo,0,90e-9,400e-9,vh/2,True)-tin_r; tf_=cross(vo,0,495e-9,900e-9,vh/2,False)-tin_f
    hi=vo[(tm>300e-9)&(tm<490e-9)].min(); lo=vo[(tm>800e-9)&(tm<990e-9)].max(); hib=vb[(tm>800e-9)&(tm<990e-9)].min()
    rows.append((c,t,vl,vh,f"tPLH {tr_*1e9:.2f} ns tPHL {tf_*1e9:.2f} ns  out high {hi:.2f} low {lo:.3f} outb high {hib:.2f}"))
for r in rows: print(*r)
