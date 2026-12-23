"""Standard-cell clock generator (sky130_fd_sc_hd), same topology and node names as analog/cells.py clockgen().
Delay elements are chains of one non-inverting delay cell (default dlygate4sd3_1)."""
def cell(n, name, ins, out):
    pins = {'inv': 'A', 'nor2': 'A B', 'nand2': 'A B', 'dly': 'A'}
    return f"X{n} {' '.join(ins)} 0 0 vdda vdda {out} sky130_fd_sc_hd__{name}\n"
def chain(n, a, y, N, dc):
    s = ''; prev = a
    for i in range(N):
        out = y if i == N - 1 else f"{n}_d{i}"
        s += cell(f"{n}{i}", dc, [prev], out); prev = out
    return s
def clockgen_sc(n, clk, vdd='vdda', Ng=8, Ne=8, Nc=48, dc='dlygate4sd3_1', dcc=None, drv='inv_16', pre='inv_4', core='nor2_2'):
    dcc = dcc or dc
    s  = cell(f"{n}ck", 'inv_2', [clk], f"{n}clkb")
    s += cell(f"{n}n1", core, [f"{n}clkb", f"{n}p2d"], f"{n}p1r")
    s += cell(f"{n}n2", core, [clk, f"{n}p1d"], f"{n}p2r")
    s += chain(f"{n}dg1", "p1", f"{n}p1d", Ng, dc) + chain(f"{n}dg2", "p2", f"{n}p2d", Ng, dc)
    s += cell(f"{n}a1", pre, [f"{n}p1r"], f"{n}p1an") + cell(f"{n}a2", drv, [f"{n}p1an"], "p1a") + cell(f"{n}a3", drv, ["p1a"], "p1ab")
    s += chain(f"{n}de", "p1a", f"{n}p1e", Ne, dc)
    s += cell(f"{n}e1", pre, [f"{n}p1e"], f"{n}p1en") + cell(f"{n}e2", drv, [f"{n}p1en"], "p1") + cell(f"{n}e3", drv, ["p1"], "p1b")
    s += cell(f"{n}b1", pre, [f"{n}p2r"], f"{n}p2n") + cell(f"{n}b2", drv, [f"{n}p2n"], "p2") + cell(f"{n}b3", drv, ["p2"], "p2b")
    s += chain(f"{n}dc", "p1a", f"{n}p1c", Nc, dcc)
    s += cell(f"{n}cn", 'nand2_2', ["p1a", f"{n}p1c"], f"{n}ccn") + cell(f"{n}cb", 'inv_4', [f"{n}ccn"], "cc")
    return s
