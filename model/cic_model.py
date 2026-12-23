"""Bit-accurate Python model of rtl/cic3.v (modular arithmetic, W bits) and the OUTW-bit output wrapper; order is a parameter."""
def cic(bits, log2r=9, order=3):
    """bits: iterable of 0/1. Returns the dout words, one per R input bits (same timing as the RTL)."""
    R = 1 << log2r; W = order * log2r + 1; mask = (1 << W) - 1
    ints = [0] * order; dly = [0] * order; out = []
    for n, b in enumerate(bits):
        x = int(b)
        for k in range(order):                      # non-delaying cascade of integrators
            ints[k] = (ints[k] + x) & mask; x = ints[k]
        if n % R == R - 1:
            v = x
            for k in range(order):
                nxt = (v - dly[k]) & mask; dly[k] = v; v = nxt
            out.append(v)
    return out
def code(w, log2r=9, order=3, outw=16):
    return min(w >> (order * log2r - outw), (1 << outw) - 1)
