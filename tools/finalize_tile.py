"""top_routed.gds -> gds/<TOP>.gds : rename top cell, clip metal to the tile boundary, add pin-purpose shapes and pin labels from the LEF. usage: python3 -I finalize.py in.gds in.lef out.gds NEWNAME"""
import klayout.db as db, re, sys
src,lef,out,NEW=sys.argv[1:5]
l=db.Layout(); l.read(src); t=l.top_cell(); OLD=t.name; t.name=NEW
BND=db.Box(0,0,319240,225760)
# clip every drawing layer of the top cell's flat shapes to the boundary (only met4 sticks out, by 10 nm)
for li in l.layer_indexes():
    i=l.get_info(li)
    if i.layer in (67,68,69,70,71) and i.datatype==20:
        r=db.Region(t.shapes(li))
        if not (r.bbox()&BND)==r.bbox() if not r.is_empty() else False:
            r2=r&db.Region(BND); t.shapes(li).clear(); t.shapes(li).insert(r2); print('clipped',(i.layer,i.datatype),r.bbox(),'->',r2.bbox())
pin=l.layer(71,16); lab=l.layer(71,5); d=l.layer(71,20)
txt=open(lef).read(); n=0
for m in re.finditer(r'PIN (\S+)(.*?)END \1',txt,re.S):
    x1,y1,x2,y2=[round(float(v)*1000) for v in re.findall(r'RECT ([-\d. ]+);',m.group(2))[0].split()]
    b=db.Box(x1,y1,x2,y2); t.shapes(d).insert(b); t.shapes(pin).insert(b)
    t.shapes(lab).insert(db.Text(m.group(1),db.Trans((x1+x2)//2,(y1+y2)//2))); n+=1
# precheck 'nwell space to urpm' (>= 0.7 um): the right nwell edge of the CMFB pfet (sky130_fd_pr__pfet_g5v0d10v5_TRN9GB, 4 instances) is 0.1 um from the sense resistor's urpm.
# Trim that nwell edge by 0.6 um (nwell stays 0.4 um beyond the p+ diffusion on that side).
pc=l.cell('sky130_fd_pr__pfet_g5v0d10v5_TRN9GB')
if pc is not None:
    nl=l.layer(64,20); r=db.Region(pc.shapes(nl)); pc.shapes(nl).clear(); pc.shapes(nl).insert(r-db.Region(db.Box(5125,-10000,10000,10000))); print('nwell trimmed in',pc.name)
l.write(out); print('pins',n,'top',OLD,'->',NEW)
