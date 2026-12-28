"""Fault-injected copies of lvs/tile_sch.spice (each must fail the flat LVS): sampling phases swapped on the input switch, DAC comparator phases swapped, cap-array nodes b and t swapped,
vcm replica disabled, down-shifter on the 3.3 V rail instead of 1.8 V, decimator rst_n tied to ground.  usage: python3 make_neg_tile.py (run in layout/tile2x2)"""
import os
H = os.path.dirname(os.path.abspath(__file__)); s = open(os.path.join(H, 'lvs', 'tile_sch.spice')).read()
def put(n, a, b):
    assert s.count(a) == 1, (n, a); open(os.path.join(H, 'lvs', 'ref', f'neg_{n}.spice'), 'w').write(s.replace(a, b))
put('phase_swap', 'Xxsin ua[0] b p1 p1b', 'Xxsin ua[0] b p2 p2b')
put('dac_swap', 'Xxdp ua[1] dac q qb', 'Xxdp ua[1] dac qb q')
put('cap_nodes', 'Xxcap g t b ua[5]', 'Xxcap g b t ua[5]')
put('vcm_en', 'Xxvcm ua[3] VAPWR VGND VAPWR VGND', 'Xxvcm ua[3] VAPWR VGND VGND VAPWR')
put('ls_rail', 'Xxls2 q qd VDPWR VGND', 'Xxls2 q qd VAPWR VGND')
put('rst_n_gnd', 'Xxdec clkd ena rst_n ', 'Xxdec clkd ena VGND ')
print('6 negative references written')
