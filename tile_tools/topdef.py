"""1.8 V Tiny Tapeout 1x2 tile (161 x 225.76 um, template tt_analog_1x2.def, VDPWR/VGND only), derived from layout/tile1v8/topdef.py (2x2). 2x2 text follows: 1.8 V Tiny Tapeout 2x2 tile (one supply, no level shifters), derived from layout/tile2x2/topdef.py: blocks, floorplan, nets.  Units um in this file.  Everything here is data; top_geom.py and top_route.py read it.
Frame: tt_analog_1x2.def (die 319.24 x 225.76), pins re-read from ../../def/tt_analog_1x2.def by tile_pins()."""
import os, re, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', 'blocks18')               # 1.8 V block GDS files and schematics (copied from the cell folders by layout/tile1v8/sync_blocks.sh)
DIE = (161.0, 225.76)
NXY = (int(math.ceil(161.0 / 0.35)) + 1, 647)
GRID = 0.35

# cell name -> (gds, schematic)
BLOCKS = {
    'ota_core':     ('ota_core.gds', 'ota_core_sch.spice'),
    'cap_array':    ('cap_array.gds', 'cap_array_sch.spice'),
    'comp18':       ('comp18.gds', 'comp_sch.spice'),
    'vcm_replica':  ('vcm_replica.gds', 'vcm_replica_sch.spice'),
    'tg_1v8':       ('tg_1v8.gds', 'tg_1v8_sch.spice'),
    'tt_um_cic2_decimator': ('tt_um_cic2_decimator_crop.gds', None),       # decimator + standard-cell clock generator, hardened (layout/dec_clk)
}
TOPLEVEL_LABELS = {'tt_um_cic2_decimator'}              # only the labels of the macro's own top cell are pins (the std cells inside carry hundreds of A/B/VPWR labels)

# instance -> (cell, lower-left x, lower-left y) of the block bounding box, um.  The origin used for placement is derived (multiple of GRID).
LL = {
    'xdec': ('tt_um_cic2_decimator', 0.0, 133.5),        # the cropped hardened macro is 161.0 x 87.04 um: it fills the die width and sits under the digital pins
    'xcmp': ('comp18', 8.0, 4.0),
    'xvcm': ('vcm_replica', 92.0, 4.0),
    'xota': ('ota_core', 118.0, 4.0),
    'xcap': ('cap_array', 8.0, 60.0),
    'xsin': ('tg_1v8', 98.0, 72.0),
    'xst1': ('tg_1v8', 112.0, 72.0),
    'xst2': ('tg_1v8', 126.0, 72.0),
    'xsb2': ('tg_1v8', 98.0, 88.0),
    'xdp':  ('tg_1v8', 112.0, 88.0),
    'xdn':  ('tg_1v8', 126.0, 88.0),
}
STRIPES = {'VGND': (158.4, 160.0), 'VDPWR': (155.6, 157.2)}      # x ranges, um; they run only over the analog area (the macro fills the width above y = 133.5); power pins need >= 1.2 um met4
STRIPE_Y = (4.0, 221.76)      # the pin check wants power pins within 10 um of the top edge (die height 225.76)


def block_bbox(cell):
    try: import pya
    except ImportError: import klayout.db as pya
    l = pya.Layout(); l.read(os.path.join(BASE, BLOCKS[cell][0])); b = l.top_cell().bbox()
    return b.left / 1e3, b.bottom / 1e3, b.right / 1e3, b.top / 1e3


def _origins():
    out = {}
    cache = {}
    for i, (cell, x, y) in LL.items():
        if cell not in cache: cache[cell] = block_bbox(cell)
        l, b, r, t = cache[cell]
        ox = math.ceil(round((x - l) / GRID, 6)) * GRID; oy = math.ceil(round((y - b) / GRID, 6)) * GRID
        out[i] = (cell, round(ox, 2), round(oy, 2))
    return out
FLOORPLAN = _origins()


def tile_pins():
    """{name: (x1, y1, x2, y2)} um, met4 pin rectangles of the template DEF"""
    D = open(os.path.join(HERE, '..', '..', 'def', 'tt_analog_1x2.def')).read(); pins = {}
    for m in re.finditer(r'- (\S+) \+ NET \S+ \+ DIRECTION (\w+).*?LAYER met4 \( (-?\d+) (-?\d+) \) \( (-?\d+) (-?\d+) \)\s*\+ PLACED \( (\d+) (\d+) \)', D, re.S):
        n, d, x1, y1, x2, y2, px, py = m.groups(); px, py = int(px) / 1000, int(py) / 1000
        pins[n] = (px + int(x1) / 1000, py + int(y1) / 1000, px + int(x2) / 1000, py + int(y2) / 1000)
    assert len(pins) == 51, len(pins)
    return pins
ALLPINS = tile_pins()
TIED = tuple('uio_out[%d]' % i for i in range(2, 8)) + tuple('uio_oe[%d]' % i for i in range(2, 8))     # unused digital outputs: the TT rule says tie them to GND
TOP_PINS = {}                                             # filled below: only the pins that are wired
for k in ('ua[0]', 'ua[1]', 'ua[2]', 'ua[3]', 'ua[4]', 'ua[5]', 'ena', 'rst_n') + tuple('uo_out[%d]' % i for i in range(8)) + ('uio_out[0]', 'uio_out[1]', 'uio_oe[0]', 'uio_oe[1]') + TIED:
    TOP_PINS[k] = [ALLPINS[k]]
for n, (x0, x1) in STRIPES.items(): TOP_PINS[n] = [(x0, STRIPE_Y[0], x1, STRIPE_Y[1])]

N = {}
tgs = ('xsin', 'xst1', 'xst2', 'xsb2', 'xdp', 'xdn')
N['vdd'] = [('xcmp', 'vdda'), ('xota', 'vdda'), ('xota', 'en'), ('xvcm', 'vdda'), ('xvcm', 'en')] + [(t, 'vdd') for t in tgs] + [('xdec', 'VPWR'), ('TOP', 'VDPWR')]
N['gnd'] = [('xcmp', 'gnd'), ('xota', 'gnd'), ('xota', 'enb'), ('xvcm', 'gnd'), ('xvcm', 'enb')] + [(t, 'vss') for t in tgs] + [('xdec', 'VGND'), ('TOP', 'VGND')] + [('TOP', p) for p in TIED]
N['clk'] = [('xdec', 'clk'), ('xdec', 'ui_in[1]'), ('TOP', 'ua[4]')]     # ui_in[1] is the clock pin of the clock generator inside the hardened macro (same net as clk; see layout/dec_clk)
N['p1a'] = [('xdec', 'uio_out[2]'), ('xst1', 'en')]
N['p1ab'] = [('xdec', 'uio_out[3]'), ('xst1', 'enb')]
N['p1'] = [('xdec', 'uio_out[4]'), ('xsin', 'en')]
N['p1b'] = [('xdec', 'uio_out[5]'), ('xsin', 'enb')]
N['p2'] = [('xdec', 'uio_out[6]'), ('xst2', 'en'), ('xsb2', 'en')]
N['p2b'] = [('xdec', 'uio_out[7]'), ('xst2', 'enb'), ('xsb2', 'enb')]
N['cc'] = [('xdec', 'uio_oe[7]'), ('xcmp', 'clk')]
N['q'] = [('xcmp', 'q'), ('xdp', 'en'), ('xdn', 'enb'), ('xdec', 'ui_in[0]')]
N['qb'] = [('xcmp', 'qb'), ('xdp', 'enb'), ('xdn', 'en')]
N['vcm'] = [('xvcm', 'vcm'), ('xst1', 'a'), ('xcmp', 'inn'), ('TOP', 'ua[3]')]
N['t'] = [('xst1', 'b'), ('xst2', 'a'), ('xcap', 'cs_t')]
N['g'] = [('xst2', 'b'), ('xcap', 'g'), ('xota', 'g')]
N['out'] = [('xota', 'out'), ('xcap', 'ci_b'), ('xcmp', 'inp'), ('TOP', 'ua[5]')]
N['b'] = [('xsin', 'b'), ('xsb2', 'b'), ('xcap', 'cs_b')]
N['dac'] = [('xsb2', 'a'), ('xdp', 'b'), ('xdn', 'b')]
N['vin'] = [('xsin', 'a'), ('TOP', 'ua[0]')]
N['vrp'] = [('xdp', 'a'), ('TOP', 'ua[1]')]
N['vrn'] = [('xdn', 'a'), ('TOP', 'ua[2]')]
N['ena'] = [('xdec', 'ena'), ('TOP', 'ena')]
N['rst_n'] = [('xdec', 'rst_n'), ('TOP', 'rst_n')]
for i in range(8): N['code%d' % i] = [('xdec', 'uo_out[%d]' % i), ('TOP', 'uo_out[%d]' % i)]
for i in range(2):
    N['code%d' % (8 + i)] = [('xdec', 'uio_out[%d]' % i), ('TOP', 'uio_out[%d]' % i)]
    N['oe%d' % i] = [('xdec', 'uio_oe[%d]' % i), ('TOP', 'uio_oe[%d]' % i)]
NETS = N
POWER = ('vdd', 'gnd')
