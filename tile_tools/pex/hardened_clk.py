#!/usr/bin/env python3
"""The clock generator as it was HARDENED inside the macro layout/dec_clk, as a SPICE netlist for the loop simulations.

Source: layout/dec_clk/tt_um_cic2_decimator.nl.v (the placed-and-routed gate-level netlist of the macro that is in the tile). The clock generator is the fan-in cone of the
seven clock outputs uio_out[2..7] (p1a p1ab p1 p1b p2 p2b) and uio_oe[7] (cc) back to the clock input ui_in[1]. That cone is the 86 cells of layout/clkgen_sc (instances \\u_clkgen.*)
PLUS the cells the hardening flow added: a clkdlybuf4s25_1 on the clock input and one buf_2 on each of the seven outputs (the pin drivers). The schematic used so far
(clkgen_sc.clockgen_sc) has neither, so the phase lines were driven by the inv_16 stages directly.

Cell models: sky130_fd_sc_hd subcircuits from layout/clkgen_sc/sclib.spice (the loops already include it) and, for the cells it lacks, from layout/blocks/dec_stdcells.spice.
NOT included: wire capacitance and resistance inside the macro (gate-level netlist, no parasitics), and the macro's supply network.

usage (as a module, drop-in for clkgen_sc.clockgen_sc):  hardened_clk.clockgen_hard(n, clk, vdd='vdda')  -> netlist text (instances + the extra .subckt definitions)
usage (CLI):   python3 hardened_clk.py info                      cone statistics (no simulation)
               python3 hardened_clk.py timing <corner> <T C> <VDD>   dead times, early edge, cc delay with the same bench as layout/clkgen_sc/tb_sc.py (a few seconds)
                    env: REPO (repo root), SKY130PR (model clone), SIMTMP;  CLK=std runs the schematic clkgen_sc instead (for the comparison)
"""
import os, re, sys, json, collections
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get('REPO', os.path.abspath(os.path.join(H, '..', '..', '..')))
NL = os.path.join(REPO, 'layout', 'dec_clk', 'tt_um_cic2_decimator.nl.v')
SCLIB = os.path.join(REPO, 'layout', 'clkgen_sc', 'sclib.spice')
DECLIB = os.path.join(REPO, 'layout', 'blocks', 'dec_stdcells.spice')
OUTMAP = {'uio_out[2]': 'p1a', 'uio_out[3]': 'p1ab', 'uio_out[4]': 'p1', 'uio_out[5]': 'p1b', 'uio_out[6]': 'p2', 'uio_out[7]': 'p2b', 'uio_oe[7]': 'cc'}
CLKIN = 'ui_in[1]'
OUTPINS = {'X', 'Y', 'Q', 'Q_N', 'GCLK', 'COUT', 'SUM', 'HI', 'LO'}
POWER = {'VPWR': 'vdd', 'VPB': 'vdd', 'VGND': 'gnd', 'VNB': 'gnd'}


def _instances():
    t = open(NL).read(); out = []
    for m in re.finditer(r'^\s*(sky130_fd_sc_hd__\w+)\s+(\S+)\s*\((.*?)\);', t, re.S | re.M):
        ct, nm, body = m.groups()
        out.append((ct, nm.strip(), {p: n.strip() for p, n in re.findall(r'\.(\w+)\(([^)]*)\)', body)}))
    return out


def cone():
    """fan-in cone of the clock outputs: {instance name: (cell type, {pin: net})}"""
    inst = _instances(); drv = {}
    for ct, nm, p in inst:
        for pin, net in p.items():
            if pin in OUTPINS: drv[net] = (ct, nm, p)
    cone, q, seen = collections.OrderedDict(), collections.deque(OUTMAP), set()
    while q:
        n = q.popleft()
        if n in seen or n not in drv: continue
        seen.add(n); ct, nm, p = drv[n]; cone[nm] = (ct, p)
        q.extend(net for pin, net in p.items() if pin not in OUTPINS and pin not in POWER)
    prim = {net for ct, p in cone.values() for pin, net in p.items() if pin not in OUTPINS and pin not in POWER and net not in drv}
    assert prim == {CLKIN}, 'unexpected inputs of the clock cone: %s' % prim
    return cone


def _subckts(path):
    d = {}
    txt = open(path).read()
    for m in re.finditer(r'^\.subckt\s+(\S+)\s+([^\n]*)\n(.*?)^\.ends[^\n]*\n', txt, re.S | re.M | re.I):
        d[m.group(1).lower()] = (m.group(2).split(), m.group(0))
    return d


def _clean(s): return re.sub(r'\W', '_', s.strip('\\ '))


def clockgen_hard(n, clk, vdd='vdda', **ignored):
    """instances of the hardened clock generator; output nodes p1a p1ab p1 p1b p2 p2b cc (as clkgen_sc.clockgen_sc), supply `vdd`, ground 0"""
    sc, dec = _subckts(SCLIB), _subckts(DECLIB); c = cone(); defs, lines = {}, []
    def node(net):
        if net == CLKIN: return clk
        if net in OUTMAP: return OUTMAP[net]
        return '%sh_%s' % (n, _clean(net))
    for nm, (ct, pins) in c.items():
        key = ct.lower(); lib = sc.get(key) or dec.get(key)
        assert lib, 'no SPICE model for ' + ct
        if key not in sc: defs[key] = lib[1]                                   # cells that sclib.spice (already included by the loops) does not have
        conn = []
        for port in lib[0]:
            if port in POWER: conn.append(vdd if POWER[port] == 'vdd' else '0')
            else: conn.append(node(pins[port]))
        lines.append('X%sh_%s %s %s' % (n, _clean(nm), ' '.join(conn), ct))
    return '* hardened clock generator (layout/dec_clk netlist cone: %d cells)\n' % len(c) + ''.join(d.replace('\n\n', '\n') if d.endswith('\n') else d + '\n' for d in defs.values()) + '\n'.join(lines) + '\n'


def info():
    c = cone(); k = collections.Counter(ct.replace('sky130_fd_sc_hd__', '') for ct, p in c.values())
    added = {nm: ct.replace('sky130_fd_sc_hd__', '') for nm, (ct, p) in c.items() if not nm.startswith('\\u_clkgen')}
    print('hardened clock generator: %d cells %s' % (len(c), dict(k))); print('added by the hardening flow (not in the 86-cell schematic):', added)


def timing(corner, temp, vdd):
    S = os.path.join(REPO, 'layout', 'clkgen_sc'); os.environ.setdefault('SC', S)
    sys.path[:0] = [REPO + '/analog', REPO + '/common', S]
    import mylib, cells, clkgen_sc, tb_clk
    _lib = mylib.lib
    def lib2(c, rc=None):
        R = mylib.R
        return _lib(c, rc) + f'.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__{c}.corner.spice"\n.include "{R}/cells/pfet_01v8_hvt/sky130_fd_pr__pfet_01v8_hvt__mismatch.corner.spice"\n.include "{SCLIB}"\n'
    mylib.lib = lib2
    if os.environ.get('CLK') == 'std': cells.clockgen = lambda n, clk, vdd='vdda', **dk: clkgen_sc.clockgen_sc(n, clk, vdd)
    else: cells.clockgen = lambda n, clk, vdd='vdda', **dk: clockgen_hard(n, clk, vdd)
    r = tb_clk.main(corner, temp, vdd); r['clock_generator'] = os.environ.get('CLK', 'hardened'); return r


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'info': info()
    elif len(sys.argv) > 4 and sys.argv[1] == 'timing': print(json.dumps(timing(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))))
    else: sys.exit(__doc__)
