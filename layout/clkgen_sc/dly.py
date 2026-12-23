import os,subprocess,sys,tempfile,numpy as np
R=os.environ['SKY130PR']; HERE=os.path.dirname(os.path.abspath(__file__))
def lib(c):
    return f'''.include "{R}/cells/nfet_01v8/sky130_fd_pr__nfet_01v8__{c}.corner.spice"
.include "{R}/cells/pfet_01v8/sky130_fd_pr__pfet_01v8__{c}.corner.spice"
.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"
.include "{R}/models/corners/{c}/nonfet.spice"
.include "{R}/models/r+c/res_typical__cap_typical.spice"
.include "{R}/models/r+c/res_typical__cap_typical__lin.spice"
.include "{R}/models/all.spice"
.include "{R}/cells/nfet_01v8/sky130_fd_pr__nfet_01v8__mismatch.corner.spice"
.include "{R}/cells/pfet_01v8/sky130_fd_pr__pfet_01v8__mismatch.corner.spice"
.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"
.include "{HERE}/sclib.spice"
'''
def tpd(cell,c='tt',T=27,v=1.8,cl=5e-15,pins='A X'):
    net=f"* t\n{lib(c)}\n.temp {T}\nVd vpwr 0 {v}\nVin a 0 PULSE(0 {v} 20n 0.1n 0.1n 200n 400n)\nX1 a 0 0 vpwr vpwr y sky130_fd_sc_hd__{cell}\nCl y 0 {cl}\n.control\ntran 0.05n 420n\nwrdata OUT v(a) v(y)\n.endc\n.end\n"
    d=tempfile.mkdtemp(); out=d+'/o'; open(d+'/t.cir','w').write(net.replace('OUT',out))
    subprocess.run(['ngspice','-b',d+'/t.cir'],capture_output=True)
    a=np.loadtxt(out); t=a[:,0]; h=v/2
    def cross(x,rise,t0):
        s=x>h
        idx=np.where((~s[:-1]&s[1:]) if rise else (s[:-1]&~s[1:]))[0]
        idx=[i for i in idx if t[i]>t0][0]
        return t[idx]+(h-x[idx])*(t[idx+1]-t[idx])/(x[idx+1]-x[idx])
    ar=cross(a[:,1],1,0); inv=cell.startswith('inv'); yr=cross(a[:,3],not inv,ar-1e-9); af=cross(a[:,1],0,ar); yf=cross(a[:,3],inv,af-1e-9)
    return (yr-ar)*1e9,(yf-af)*1e9
if __name__=='__main__':
    for cell in sys.argv[1:]:
        print(cell,' '.join(f"{c}/{T}/{v}:{r:.2f}r,{f:.2f}f" for c,T,v in (('tt',27,1.8),('ss',100,1.6),('ff',-40,1.95)) for r,f in [tpd(cell,c,T,v)]))
