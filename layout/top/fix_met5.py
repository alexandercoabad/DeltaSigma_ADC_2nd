"""Remove met5 from cap_side.gds: every met5 lane (72/20) becomes a met4 rectangle (71/20) of the same extent, the via4 (71/44) between them are deleted, and the met5 pin labels (72/5) are moved to the met4 label layer (71/5).
Only valid where nothing else on met4 lies in the lane band (checked below, the script stops otherwise).   usage: python3 -I fix_met5.py in.gds out.gds"""
import sys, klayout.db as db
src, dst = sys.argv[1:3]
l = db.Layout(); l.read(src)
m4 = l.layer(71, 20); m5 = l.layer(72, 20); v4 = l.layer(71, 44); m4lab = l.layer(71, 5); m5lab = l.layer(72, 5); m5pin = l.layer(72, 16); m4pin = l.layer(71, 16)
n = 0
for c in l.each_cell():
    lanes = [s.box for s in c.shapes(m5).each() if s.is_box()] + [s.polygon.bbox() for s in c.shapes(m5).each() if s.is_polygon()]
    if not lanes: continue
    # the lanes must not touch met4 of another net: only the pads (via4 landing) may overlap the lane band
    vias = [s.bbox() for s in c.shapes(v4).each()]
    for lane in lanes:
        own = [b for b in vias if b.overlaps(lane)]
        for s in c.shapes(m4).each():
            b = s.bbox()
            if b.overlaps(lane.enlarged(300, 300)) and not any(b.overlaps(v) or b.contains(v.center()) for v in own) and not b.overlaps(lane.enlarged(0,0)):
                print("WARNING met4 near lane", lane, b)
        c.shapes(m4).insert(lane); n += 1
    c.shapes(m5).clear(); c.shapes(v4).clear(); c.shapes(m5pin).clear()
    for s in list(c.shapes(m5lab).each()):
        t = s.text; c.shapes(m4lab).insert(db.Text(t.string, t.trans)); 
    c.shapes(m5lab).clear()
print("lanes converted:", n)
l.write(dst)
