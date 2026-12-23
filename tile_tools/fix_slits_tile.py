"""post-route repair: fill met3/met4 slits narrower than the 0.30 um spacing rule between two pieces of metal.  The fill is the box spanned by the two facing edges.  A slit between two different nets would short them;
LVS (run afterwards) catches that, and a count of the fills is printed."""
import pya, os, sys
path = os.environ['GDS']
ly = pya.Layout(); ly.read(path); top = ly.top_cell()
for name, (a, b) in {'met3': (70, 20), 'met4': (71, 20)}.items():
    li = ly.find_layer(a, b); R = pya.Region(top.begin_shapes_rec(li)).merged()
    n = 0; newboxes = []
    for it in range(3):
        ep = R.space_check(300, False, pya.Region.Euclidian)
        boxes = []
        for e in ep.each():
            e1, e2 = e.first, e.second
            if e1.dy() == 0 and e2.dy() == 0:                 # facing horizontal edges: fill the span they share
                x0 = max(min(e1.p1.x, e1.p2.x), min(e2.p1.x, e2.p2.x)); x1 = min(max(e1.p1.x, e1.p2.x), max(e2.p1.x, e2.p2.x))
                y0 = min(e1.p1.y, e2.p1.y); y1 = max(e1.p1.y, e2.p1.y)
                if x1 <= x0: continue
                if x1 - x0 < 600:                               # partial overlap of two pads/wires: take the union of their extents next to the gap, so that no 0.3 um neck with steps is left
                    lo = (R & pya.Region(pya.Box(x0 - 400, y0 - 2, x1 + 400, y0 - 1))).interacting(pya.Region(pya.Box(x0, y0 - 2, x1, y0 - 1)))
                    hi = (R & pya.Region(pya.Box(x0 - 400, y1 + 1, x1 + 400, y1 + 2))).interacting(pya.Region(pya.Box(x0, y1 + 1, x1, y1 + 2)))
                    ex = [b.bbox() for b in (lo, hi) if not b.is_empty()]
                    if len(ex) == 2: x0, x1 = min(b.left for b in ex), max(b.right for b in ex)
                bb = pya.Box(x0, y0, x1, y1)
            elif e1.dx() == 0 and e2.dx() == 0:
                y0 = max(min(e1.p1.y, e1.p2.y), min(e2.p1.y, e2.p2.y)); y1 = min(max(e1.p1.y, e1.p2.y), max(e2.p1.y, e2.p2.y))
                x0 = min(e1.p1.x, e2.p1.x); x1 = max(e1.p1.x, e2.p1.x)
                if y1 <= y0: continue
                if y1 - y0 < 600:
                    lo = (R & pya.Region(pya.Box(x0 - 2, y0 - 400, x0 - 1, y1 + 400))).interacting(pya.Region(pya.Box(x0 - 2, y0, x0 - 1, y1)))
                    hi = (R & pya.Region(pya.Box(x1 + 1, y0 - 400, x1 + 2, y1 + 400))).interacting(pya.Region(pya.Box(x1 + 1, y0, x1 + 2, y1)))
                    ex = [b.bbox() for b in (lo, hi) if not b.is_empty()]
                    if len(ex) == 2: y0, y1 = min(b.bottom for b in ex), max(b.top for b in ex)
                bb = pya.Box(x0, y0, x1, y1)
            else: continue
            if min(bb.width(), bb.height()) > 320: continue
            boxes.append(bb)
        if not boxes: break
        for bb in boxes: top.shapes(li).insert(bb); R.insert(bb); newboxes.append(bb)
        R = R.merged(); n += len(boxes)
    # close the notches that the slit fills leave in the polygons they touch (steps of a few 10 nm that break the 0.30 um width rule); never within the spacing of another polygon
    g = 160; nn = 0; ns = 0
    allr = R.merged(); fillr = pya.Region(); [fillr.insert(bx) for bx in newboxes]
    touched = allr.interacting(fillr); foreign = allr - touched
    for poly in (touched.sized(g).sized(-g) - touched).each():
        if not (foreign & pya.Region(poly).sized(299)).is_empty(): ns += 1; continue
        top.shapes(li).insert(poly); nn += 1
    print('slit fill', name, n, 'notch close', nn, 'skipped', ns)
    # width rule: a router pad that ends against a pin can overlap it by a sliver, leaving a neck narrower than 0.30 um.  For every violation try fill boxes whose sides lie 0-0.4 um outside the offending edges; take the smallest one that removes the violation without creating any width or spacing error in a window around it.
    import itertools
    R = pya.Region(top.begin_shapes_rec(li)).merged(); done = 0
    for e in list(R.width_check(300, False, pya.Region.Euclidian).each()):
        B = e.bbox(); win = pya.Box(B.left - 1500, B.bottom - 1500, B.right + 1500, B.top + 1500)
        def bad(RR):
            w = RR & pya.Region(win); return w.width_check(300, False, pya.Region.Euclidian).count() + w.space_check(300, False, pya.Region.Euclidian).count()
        base = bad(R)
        if base == 0: continue
        best = None
        K = (0, 100, 200, 300, 400)
        for l, r, b, t in itertools.product(K, K, K, K):
            c = pya.Box(((B.left - l) // 10) * 10, ((B.bottom - b) // 10) * 10, -((-(B.right + r)) // 10) * 10, -((-(B.top + t)) // 10) * 10)       # on the 10 nm grid
            if c.area() <= 0: continue
            RR = R + pya.Region(c)
            if bad(RR.merged()) < base and (best is None or c.area() < best.area()): best = c
        if best is not None:
            top.shapes(li).insert(best); R = (R + pya.Region(best)).merged(); done += 1
    print('width fill', name, 'fixed', done)
ly.write(path)
