import sys,csv,klayout.db as db
gds,pins,depth=sys.argv[1],sys.argv[2],int(sys.argv[3])
l=db.Layout();l.read(gds);t=l.top_cell()
it=db.RecursiveShapeIterator(l,t,[]) 
if depth>=0: it.max_depth=depth
l2n=db.LayoutToNetlist(it)
LY={'li1':(67,20),'mcon':(67,44),'met1':(68,20),'via':(68,44),'met2':(69,20),'via2':(69,44),'met3':(70,20),'via3':(70,44),'met4':(71,20)}
R={k:l2n.make_layer(l.layer(*v),k) for k,v in LY.items()}
for a,b in (('li1','mcon'),('mcon','met1'),('met1','via'),('via','met2'),('met2','via2'),('via2','met3'),('met3','via3'),('via3','met4')): l2n.connect(R[a],R[b])
for k in ('li1','met1','met2','met3','met4'): l2n.connect(R[k])
l2n.extract_netlist()
def probe(layer,x,y):
    n=l2n.probe_net(R[layer],db.DPoint(x,y)); return n.cluster_id if n else None
STR={'gnd':296,'vddl':302,'vdda':308}
ref={k:probe('met4',x+1,100) for k,x in STR.items()}
print('stripe clusters',ref)
bad={}
for p in csv.DictReader(open(pins)):
    if p['net'] not in STR or p['inst']=='TOP': continue
    ok=False
    for ly in ('li1','met1','met2','met3','met4'):
        if probe(ly,float(p['x_um']),float(p['y_um']))==ref[p['net']]: ok=True;break
    if not ok: bad.setdefault(p['net'],[]).append((p['inst'],p['pin']))
for k,v in bad.items(): print(k,'not on the stripe net at pin location:',len(v),v[:12])
print('done')
