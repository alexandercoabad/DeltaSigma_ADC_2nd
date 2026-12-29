"""Common data for the top router: obstacle regions, terminals (pin polygons), pin-access stacks.  Units: nm (integer)."""
import csv, collections, math
import klayout.db as db
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
LAYERS = ['li1', 'met1', 'met2', 'met3', 'met4']
GDS = {'li1': (67, 20), 'met1': (68, 20), 'met2': (69, 20), 'met3': (70, 20), 'met4': (71, 20), 'mcon': (67, 44), 'via1': (68, 44), 'via2': (69, 44), 'via3': (70, 44), 'capm': (89, 44)}
SPACE = {'li1': 170, 'met1': 140, 'met2': 140, 'met3': 300, 'met4': 300}
CUT = {('li1', 'met1'): ('mcon', 170, 190), ('met1', 'met2'): ('via1', 150, 170), ('met2', 'met3'): ('via2', 200, 200), ('met3', 'met4'): ('via3', 200, 200)}
PAD = {'li1': 250, 'met1': 260, 'met2': 280, 'met3': 340, 'met4': 340}
def load_regions(path=D + 'top_placed.gds'):
    lay = db.Layout(); lay.read(path); top = lay.top_cell(); R = {}
    for n, k in GDS.items():
        i = lay.find_layer(*k); R[n] = db.Region(top.begin_shapes_rec(i)).merged() if i is not None else db.Region()
    return lay, top, R
def load_pins():
    rows = list(csv.DictReader(open(D + 'pins.csv'))); return rows
def box(cx, cy, w, h=None):
    h = w if h is None else h; return db.Box(int(round(cx - w / 2)), int(round(cy - h / 2)), int(round(cx + w / 2)), int(round(cy + h / 2)))
