"""Fault-injected copies of comp_sch.spice; each must make LVS fail: inputs swapped, tail width changed, one reset PMOS gate moved to vdda, output inverter pfet width halved."""
import re
s = open('comp_sch.spice').read()
swap = re.sub(r'(Xl1_0 \S+ )cin', r'\1vcm', s); swap = re.sub(r'(Xl2_0 \S+ )vcm', r'\1cin', swap)
assert swap != s; open('ref/neg_inputs_swapped.spice', 'w').write(swap)
w = re.sub(r'(Xlt_0 .*? w=)[0-9.]+', r'\g<1>2.0000', s, count=1); assert w != s; open('ref/neg_tail_width.spice', 'w').write(w)
g = re.sub(r'(Xl7_0 \S+ )pl', r'\1vdda', s, count=1); assert g != s; open('ref/neg_reset_gate.spice', 'w').write(g)
i = re.sub(r'(Xi1p_0 .*? w=)[0-9.]+', r'\g<1>2.0000', s, count=1); assert i != s; open('ref/neg_inv_width.spice', 'w').write(i)
