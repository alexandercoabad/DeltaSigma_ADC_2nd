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
# precheck 'nwell space to urpm' (>= 0.7 um): the CMFB pfet sky130_fd_pr__pfet_g5v0d10v5_TRN9GB (4 instances) has an n-tap guard-ring bar on its right
# side, and its nwell edge (tap + 0.33 um) is 0.1 um from the urpm of the 1 Mohm sense resistor. Fix: remove the RIGHT guard-ring bar (the rest of the ring
# and the left bar stay, same net), cut the ring top/bottom bars at x = 4.78 um, and trim the nwell (and hvi) right edge to x = 5.125 um (tap edge 4.78 + 0.345).
pc=l.cell('sky130_fd_pr__pfet_g5v0d10v5_TRN9GB')
if pc is not None:
    def clip(ly,xmax,drop_licon=False):
        ii=l.find_layer(*ly)
        if ii is None: return
        r=db.Region(pc.shapes(ii)); pc.shapes(ii).clear(); pc.shapes(ii).insert(r&db.Region(db.Box(-20000,-20000,xmax,20000)))
    clip((65,44),4780); clip((93,44),4905); clip((67,20),4900)
    for ly in ((66,44),(67,44)):   # contacts of the removed bar (those with left edge > 4.78 um); S/D contacts are at x < 4.7
        ii=l.find_layer(*ly); r=db.Region(pc.shapes(ii)); rm=db.Region(db.Box(4780,-20000,20000,20000))
        keep=r-r.interacting(rm); pc.shapes(ii).clear(); pc.shapes(ii).insert(keep)
    clip((64,20),5125); clip((75,20),5125)
    # body tie: the parent (cmfb) lands li1+mcon on the removed bar at local x 5.005..5.400, y 0.955..1.455 um; the ring li1 now ends at x 4.90, so add a li1 strap
    # (x 4.85..5.10, y 0.955..3.595) from the ring top bar to that parent li1. Without it the nwell of the 4 core pfets floats (found by LVS, 30 Dec 2026).
    pc.shapes(l.find_layer(67,20)).insert(db.Box(4850,955,5100,3595))
    print('pfet guard-ring right bar removed, nwell trimmed in',pc.name)
l.write(out); print('pins',n,'top',OLD,'->',NEW)
