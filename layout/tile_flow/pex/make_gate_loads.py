"""Build gate_loads/tile_pex_with_shifters_half.spice for the HALF-SIZE tile: tile_pex_pruned.spice (renamed dsm_top_core) plus the extracted
thick-oxide level shifters on q and clk (levelshift_ext.spice, 1.8 V rail), with assumed 5 fF (q) and 30 fF (clk) loads on their outputs.
The wrapper subckt keeps the name dsm_top_pex so tb_top_sndr.py can use it through NETLIST=. usage: python3 make_gate_loads.py"""
import os, re
H = os.path.dirname(os.path.abspath(__file__))
core = open(os.path.join(H, 'tile_pex_pruned.spice')).read()
assert '.subckt dsm_top_pex' in core
core = core.replace('.subckt dsm_top_pex', '.subckt dsm_top_core', 1)
ls = open(os.path.join(H, '..', '..', 'levelshift', 'levelshift_ext.spice')).read()
wrap = """
* gate loads of the two thick-oxide level shifters (q and clk) in the tile, extracted shifter cells,
* shifter outputs loaded with assumed decimator-side capacitance (q: 5 fF, clk: 30 fF); 1.8 V rail
.subckt dsm_top_pex vdda gnd clk vin vrp vrn vcm q qb g out
Xcore vdda gnd clk vin vrp vrn vcm q qb g out dsm_top_core
Vl vddl gnd 1.8
Xlsq gnd q oq vddl levelshift
Xlsc gnd clk oc vddl levelshift
Cq oq gnd 5f
Cc oc gnd 30f
.ends
"""
os.makedirs(os.path.join(H, 'gate_loads'), exist_ok=True)
open(os.path.join(H, 'gate_loads', 'tile_pex_with_shifters_half.spice'), 'w').write(core.rstrip() + '\n\n' + ls + '\n' + wrap)
print('written')
