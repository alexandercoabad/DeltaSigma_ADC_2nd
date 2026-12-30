"""flat power-net polygons (met1..met4 + via..via3, decimator macro only on met4) of the tile -> pw/net_<name>_<layer>.gds-like pickles via klayout region wkt files"""
import sys,klayout.db as db,pickle
gds=sys.argv[1]
l=db.Layout();l.read(gds);t=l.top_cell()
dec=[c.cell_index() for c in l.each_cell() if c.name=='dec']
print('dec cells',dec)
LY={'met1':(68,20),'via':(68,44),'met2':(69,20),'via2':(69,44),'met3':(70,20),'via3':(70,44),'met4':(71,20)}
dcell=l.cell(dec[0]); sub=[l.cell(i) for i in dcell.called_cells()]+[dcell]
for c in sub:
    for k,v in LY.items():
        if k!='met4': c.shapes(l.layer(*v)).clear()
l2n=db.LayoutToNetlist(db.RecursiveShapeIterator(l,t,[]))
R={k:l2n.make_layer(l.layer(*v),k) for k,v in LY.items()}
for a,b in (('met1','via'),('via','met2'),('met2','via2'),('via2','met3'),('met3','via3'),('via3','met4')): l2n.connect(R[a],R[b])
for k in ('met1','met2','met3','met4'): l2n.connect(R[k])
l2n.extract_netlist()
STR={'gnd':297,'vddl':303,'vdda':309}
out={}
for net,x in STR.items():
    n=l2n.probe_net(R['met4'],db.DPoint(x,100)); print(net,'cluster',n.cluster_id)
    out[net]={}
    for k in LY:
        sh=db.Shapes(); l2n.shapes_of_net(n,R[k],True,sh)
        r=db.Region(sh).merged(); out[net][k]=[ [(p.x,p.y) for p in poly.each_point_hull()] for poly in r.each()]
        print('  ',k,r.count(),round(r.area()/1e6,1),'um2')
pickle.dump(out,open(sys.argv[2],'wb'))
