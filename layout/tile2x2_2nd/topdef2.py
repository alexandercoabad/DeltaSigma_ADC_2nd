"""Block-level netlist of the second-order 3.3 V loop on the 2x2 tile (caps set E).  Derived from sim/dsm2_fd.py (28 Dec 2026): per side s in {p,n} and integrator i in {1,2}:
OTA (self-biased inverter: header, pfet, nfet, footer), Cs (t-b), Ci (g-out), TGs sin (vin_i -> b, p1), st1 (vcm -> t, p1a), sb2 (dac -> b, p2), st2 (t -> g, p2); DAC TGs dp, dn per side;
CMFB per integrator: two sense resistors (out_ip, out_in -> cm_i) and two inverters (input cm_i, output out_ip / out_in); one vcm replica; one StrongARM comparator; one vcm capacitor.
Data only; check_netlist.py reads it.  Block pins: EXISTING = read from the first-order repo schematics; PLANNED = cells that still have to be drawn (pin names are my proposal)."""
SIDES = ('p', 'n'); INTS = (1, 2)
# block -> (pins, status)
BLOCKS = {
 'ota_core':   (('vdda', 'gnd', 'g', 'out', 'en', 'enb'), 'existing: first-order tile, OTA_SCALE 0.5 (header 150/0.5, pfet 64/2, nfet 16/2, footer 50/0.5)'),
 'vcm_replica':(('vcm', 'vdda', 'gnd', 'en', 'enb'), 'existing: 1/4 of the OTA'),
 'comp_compact':(('inp', 'inn', 'clk', 'q', 'qb', 'vdda', 'gnd'), 'existing: StrongARM + NOR latch, not the latch of the loop sim (see V33_LAYOUT_PLAN.md)'),
 'lvl_dn':     (('in', 'out', 'vddl', 'gnd'), 'existing: 3.3 V -> 1.8 V (comparator output to the decimator)'),
 'lvl_up':     (('in', 'out', 'vdda', 'gnd'), 'PLANNED: 1.8 V -> 3.3 V (no cell exists)'),
 'tg_x1':      (('a', 'b', 'en', 'enb', 'vss', 'vdd'), 'DRAWN (layout1): nfet 8/0.5, pfet 24/0.5 (the existing tg_x0p5_mf is 4/12)'),
 'cap_side':   (('cs1_t', 'cs1_b', 'ci1_g', 'ci1_o', 'cs2_t', 'cs2_b', 'ci2_g', 'ci2_o'), 'DRAWN (layout1): Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF, common unit about 0.125 pF'),
 'cap_vcm':    (('vcm', 'gnd'), 'DRAWN (layout1): 10 pF as 10 units of 22.2 um'),
 'cmfb_inv':   (('in', 'out', 'vdda', 'gnd', 'en', 'enb'), 'PLANNED: self-biased inverter, width 20 um (cmfb_w), copy of the vcm replica geometry'),
 'rsense':     (('a', 'b', 'gnd'), 'PLANNED: 1 MOhm'),
 'dec':        (('VPWR', 'VGND', 'clk', 'ena', 'rst_n', 'ui_in[0]', 'ui_in[1]', 'uo_out[0]', 'uo_out[1]', 'uio_out[2]', 'uio_out[3]', 'uio_out[4]', 'uio_out[5]', 'uio_out[6]', 'uio_out[7]', 'uio_oe[7]'), 'existing: 1x1 macro tt_um_cic3_decimator (the pins used here)'),
}
INST = {'xdec': 'dec', 'xvrep': 'vcm_replica', 'xcmp': 'comp_compact', 'xlsd': 'lvl_dn', 'xcapp': 'cap_side', 'xcapn': 'cap_side', 'xcapv': 'cap_vcm'}
for s in SIDES:
    for i in INTS:
        INST[f'xo{i}{s}'] = 'ota_core'; INST[f'xcf{i}{s}'] = 'cmfb_inv'; INST[f'xrs{i}{s}'] = 'rsense'
        for t in ('sin', 'st1', 'sb2', 'st2'): INST[f'x{t}{i}{s}'] = 'tg_x1'
    for t in ('dp', 'dn'): INST[f'x{t}{s}'] = 'tg_x1'
PH = ('p1a', 'p1ab', 'p1', 'p1b', 'p2', 'p2b', 'cc')
for ph in PH: INST[f'xls_{ph}'] = 'lvl_up'
N = {}
def add(net, *pins): N.setdefault(net, []).extend(pins)
# power: vdda = VAPWR 3.3 V, vddl = VDPWR 1.8 V, gnd = VGND.  en (header/footer on) = vdda, enb = gnd
for inst, b in INST.items():
    if b in ('ota_core', 'vcm_replica', 'cmfb_inv'): add('vdda', (inst, 'vdda'), (inst, 'en')); add('gnd', (inst, 'gnd'), (inst, 'enb'))
    if b == 'comp_compact': add('vdda', (inst, 'vdda')); add('gnd', (inst, 'gnd'))
    if b == 'tg_x1': add('vdda', (inst, 'vdd')); add('gnd', (inst, 'vss'))
    if b == 'lvl_up': add('vdda', (inst, 'vdda')); add('gnd', (inst, 'gnd'))
    if b == 'lvl_dn': add('vddl', (inst, 'vddl')); add('gnd', (inst, 'gnd'))
    if b in ('cap_vcm', 'rsense'): add('gnd', (inst, 'gnd'))
add('vdda', ('TOP', 'VAPWR')); add('gnd', ('xdec', 'VGND'), ('TOP', 'VGND')); add('vddl', ('xdec', 'VPWR'), ('TOP', 'VDPWR'))
# vcm
add('vcm', ('xvrep', 'vcm'), ('xcapv', 'vcm'), ('xcmp', 'inn'), ('TOP', 'ua[3]'))   # NOTE: comparator reference: the loop sim compares out2p with out2n, see below
# per side / integrator
for s in SIDES:
    for i in INTS:
        g, out, t, b = f'g{i}{s}', f'out{i}{s}', f't{i}{s}', f'b{i}{s}'; cap = 'xcapp' if s == 'p' else 'xcapn'
        add(g, (f'xo{i}{s}', 'g'), (f'xst2{i}{s}', 'b'), (cap, f'ci{i}_g'))
        add(out, (f'xo{i}{s}', 'out'), (cap, f'ci{i}_o'), (f'xrs{i}{s}', 'a'), (f'xcf{i}{s}', 'out'))
        add(t, (f'xst1{i}{s}', 'b'), (f'xst2{i}{s}', 'a'), (cap, f'cs{i}_t'))
        add(b, (f'xsin{i}{s}', 'b'), (f'xsb2{i}{s}', 'b'), (cap, f'cs{i}_b'))
        add(f'cm{i}{s}x', (f'xrs{i}{s}', 'b'))          # joined with the other side below
        add(f'dac{s}', (f'xsb2{i}{s}', 'a'))
        add('vcm', (f'xst1{i}{s}', 'a'))
        add('p1', (f'xsin{i}{s}', 'en')); add('p1b', (f'xsin{i}{s}', 'enb'))
        add('p1a', (f'xst1{i}{s}', 'en')); add('p1ab', (f'xst1{i}{s}', 'enb'))
        add('p2', (f'xsb2{i}{s}', 'en'), (f'xst2{i}{s}', 'en')); add('p2b', (f'xsb2{i}{s}', 'enb'), (f'xst2{i}{s}', 'enb'))
    add(f'vin{s}', ('xsin1' + s, 'a'))
    add('out1' + s, ('xsin2' + s, 'a'))
    add(f'dac{s}', (f'xdp{s}', 'b'), (f'xdn{s}', 'b'))
    qa, qb = ('q', 'qb') if s == 'p' else ('qb', 'q')
    add(qa, (f'xdp{s}', 'en'), (f'xdn{s}', 'enb')); add(qb, (f'xdp{s}', 'enb'), (f'xdn{s}', 'en'))
    add('vrp', (f'xdp{s}', 'a')); add('vrn', (f'xdn{s}', 'a'))
# CMFB: sense node of integrator i joins the p and n resistor and drives both inverters
for i in INTS:
    N[f'cm{i}'] = N.pop(f'cm{i}px') + N.pop(f'cm{i}nx') + [(f'xcf{i}p', 'in'), (f'xcf{i}n', 'in')]
    # the inverter output joins the same integrator output (already added through 'out')
# the n-side CMFB inverter output is out{i}n (added above); sense resistors a-pins are out{i}p / out{i}n (added above)
# comparator on out2p / out2n: the loop sim decides on out2p vs out2n.  (the vcm net above must not carry xcmp.inn: fix)
N['vcm'] = [p for p in N['vcm'] if p != ('xcmp', 'inn')]
add('out2p', ('xcmp', 'inp'), ('TOP', 'ua[5]')); add('out2n', ('xcmp', 'inn'))
add('q', ('xcmp', 'q'), ('xlsd', 'in')); add('qb', ('xcmp', 'qb')); add('qd', ('xlsd', 'out'), ('xdec', 'ui_in[0]'))
add('cc', ('xcmp', 'clk'))
# clock phases: macro pin -> up-shifter -> 3.3 V net
MACRO_PIN = {'p1a': 'uio_out[2]', 'p1ab': 'uio_out[3]', 'p1': 'uio_out[4]', 'p1b': 'uio_out[5]', 'p2': 'uio_out[6]', 'p2b': 'uio_out[7]', 'cc': 'uio_oe[7]'}
for ph in PH:
    add(f'{ph}_l', ('xdec', MACRO_PIN[ph]), (f'xls_{ph}', 'in')); add(ph, (f'xls_{ph}', 'out'))
# tile pins
add('vinp', ('TOP', 'ua[0]')); add('vinn', ('TOP', 'ua[4]')); add('vrp', ('TOP', 'ua[1]')); add('vrn', ('TOP', 'ua[2]'))
add('clk', ('xdec', 'clk'), ('TOP', 'clk')); add('clkg', ('xdec', 'ui_in[1]'), ('TOP', 'ui_in[1]')); add('ena', ('xdec', 'ena'), ('TOP', 'ena')); add('rst_n', ('xdec', 'rst_n'), ('TOP', 'rst_n'))
add('sdo', ('xdec', 'uo_out[0]'), ('TOP', 'uo_out[0]')); add('fs', ('xdec', 'uo_out[1]'), ('TOP', 'uo_out[1]'))
NETS = N
