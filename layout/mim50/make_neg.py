"""Fault-injected copies of cap_array_sch.spice; each must make LVS fail: 49 units instead of 50, plates swapped on one unit, one unit of the wrong size, one top plate left on a separate net."""
s = open('cap_array_sch.spice').read(); ls = s.split('\n')
def put(n, t): assert t != s, n; open(f'ref/{n}.spice', 'w').write(t)
put('neg_49_units', s.replace('XC49 vcm gnd sky130_fd_pr__cap_mim_m3_1 w=22.2 l=22.2\n', ''))
put('neg_plate_swap', s.replace('XC3 vcm gnd', 'XC3 gnd vcm'))
put('neg_wrong_size', s.replace('XC7 vcm gnd sky130_fd_pr__cap_mim_m3_1 w=22.2 l=22.2', 'XC7 vcm gnd sky130_fd_pr__cap_mim_m3_1 w=20 l=22.2'))
put('neg_top_open', s.replace('XC11 vcm gnd', 'XC11 xopen gnd'))
