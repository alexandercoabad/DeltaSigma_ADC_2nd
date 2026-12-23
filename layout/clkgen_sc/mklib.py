import re,sys,glob,os
HD=os.environ['HD']
need=sys.argv[2:]
out=[]
for c in need:
    base=re.sub(r'_\d+$','',c)
    f=f"{HD}/cells/{base}/sky130_fd_sc_hd__{c}.cdl"
    t=open(f).read()
    t=re.sub(r'\n\+',' ',t)
    for l in t.splitlines():
        if l.startswith('*'): continue
        if l.upper().startswith('.SUBCKT') or l.upper().startswith('.ENDS'): out.append(l); continue
        if l.startswith('M'):
            tok=l.split(); nm,d,g,s,b,model=tok[:6]
            kv={k:v for k,v in (x.split('=') for x in tok[6:])}
            out.append(f"X{nm} {d} {g} {s} {b} sky130_fd_pr__{model} w={kv['w']} l={kv['l']} m={kv.get('m','1')}")
open(sys.argv[1],'w').write('\n'.join(out)+'\n')
