"""Layer picture of a top GDS (nwell, diff, poly, met1-4, mimcap), same style as top_placed_layers.png.  python3 -I plot_layers.py top_routed.gds out.png 'title'"""
import sys, klayout.db as db, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
g, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
ly = db.Layout(); ly.read(g); t = ly.top_cell()
LAY = [('nwell', (64, 20), '#efe6c0', .9), ('diff', (65, 20), '#7fc97f', .9), ('poly', (66, 20), '#e06666', .85), ('met1', (68, 20), '#8fa8ee', .8), ('met2', (69, 20), '#d8b0ea', .75),
       ('met3', (70, 20), '#f0cc82', .75), ('mimcap', (89, 44), '#2ec4c4', .9), ('met4', (71, 20), '#808080', .9)]
fig, ax = plt.subplots(figsize=(16, 11.6)); lab = []
for n, k, c, a in LAY:
    i = ly.find_layer(*k)
    if i is None: continue
    r = db.Region(t.begin_shapes_rec(i)).merged(); polys = []
    for p in r.each():
        polys.append([(q.x / 1e3, q.y / 1e3) for q in p.each_point_hull()])
    ax.add_collection(PolyCollection(polys, facecolors=c, edgecolors='none' if n in ('poly', 'diff', 'nwell') else c, linewidths=.2, alpha=a)); lab.append(plt.Rectangle((0, 0), 1, 1, fc=c, label=n))
ax.add_patch(plt.Rectangle((0, 0), 319.24, 225.76, fill=False, lw=1.2)); ax.set_xlim(-3, 323); ax.set_ylim(-3, 229); ax.set_aspect('equal')
ax.legend(handles=lab, ncol=8, loc='upper center', fontsize=9); ax.set_title(title)
plt.savefig(out, dpi=120, bbox_inches='tight')
