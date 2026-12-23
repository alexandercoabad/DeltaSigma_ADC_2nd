import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import lay18
B = os.path.join(HERE, 'build'); env = dict(os.environ); env['PDK'] = 'sky130A'
magic = f"magic -dnull -noconsole -rcfile {env['PDK_ROOT']}/sky130A/libs.tech/magic/sky130A.magicrc"
devs = lay18.parse_netlist(os.path.join(HERE, 'comp_sch.spice'))
PORTS = ('inp', 'inn', 'clk', 'q', 'qb', 'vdda', 'gnd')
r = lay18.build(devs, B, magic, env, 'comp18', PORTS); print(r)
