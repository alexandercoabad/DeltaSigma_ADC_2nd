"""Decimated-output check of a saved modulator bit stream: python model of src/cic3.v (R = 256, order 3, 25-bit word) and src/cic3_adc_out.v (top OUTW bits of the 24-bit range, saturated),
then SNDR of the output code from a sine fit of the known tone.
usage: python3 sim/cic3_eval.py bits.npy M [N] [outw] > or several files:  python3 sim/cic3_eval.py "results/hd2/fd4/*_bits.npy"   (tone bin M taken from the json next to the file, default 7)
What it shows: the output rate is fclk/R = 4 kS/s; N = 8192 clocks give only 32 output samples (about 29 after the filter settles), so the SNDR is the power of the fitted tone against the residual of the
fit (noise 0 to 2 kHz, aliased noise, harmonics, CIC droop does not matter for a ratio, rounding to the output word). It is a consistency check of the 16-bit output against the in-band SNDR of the modulator, not a
precision measurement: the statistics of 29 samples are coarse (the spread over the 16 decimation phases is printed). Not checked here: equality of this Python model with the Verilog (the testbench of the repo does that).
"""
import sys, glob, json, os, numpy as np
R = 256; ORD = 3; FCLK = 1.024e6
def cic3_code(bits, phase=0, outw=16):
    d = (np.asarray(bits) > 0).astype(np.int64)                 # 1 = high, as din of cic3.v
    h = np.ones(1, dtype=np.int64)
    for _ in range(ORD): h = np.convolve(h, np.ones(R, dtype=np.int64))
    y = np.convolve(d, h)[:len(d)]                                # full-precision CIC3 output at fclk
    w = y[phase::R]                                               # decimate; range 0 .. R**3
    sh = w >> (ORD*8 - outw)
    return np.minimum(sh, (1 << outw) - 1), w
def fit_sndr(x, M, N, skip=3):
    n = np.arange(len(x)); f = M/N*FCLK/ (FCLK/R)                  # cycles per output sample
    n = n[skip:]; y = x[skip:].astype(float)
    A = np.c_[np.sin(2*np.pi*f*n), np.cos(2*np.pi*f*n), np.ones_like(n, dtype=float)]
    c, *_ = np.linalg.lstsq(A, y, rcond=None); r = y - A@c
    return 10*np.log10((c[0]**2 + c[1]**2)/2 / r.var()), float(np.hypot(c[0], c[1]))
def strict(b, M, N, osr=256):
    b = np.asarray(b, float); w = np.hanning(N+1)[:-1]; nb = N//(2*osr)
    P = np.abs(np.fft.rfft((b - (b*w).sum()/w.sum())*w))**2; P[0] = 0
    ks = [k for k in range(1, nb+1) if not (M-1 <= k <= M+1)]
    return 10*np.log10(P[M-1:M+2].sum()/P[ks].sum())
if __name__ == '__main__':
    files = []
    for a in sys.argv[1:]: files += sorted(glob.glob(a))
    print("| file | in-band strict SNDR (dB) | output SNDR 16-bit, median of 16 phases (dB) | spread min / max (dB) | output SNDR unrounded (dB) | tone amplitude (fraction of half range, after CIC droop) |\n|---|---|---|---|---|---|")
    for f in files:
        b = np.load(f); N = len(b); jf = f.replace('_bits.npy', '.json'); M = 7; osr = 256
        if os.path.exists(jf):
            j = json.load(open(jf)); M = int(j.get('M', 7)); osr = int(j.get('osr', 256))
        ref = strict(b, M, N, osr)
        s16, s24 = [], []
        for ph in range(0, R, R//16):
            c, w = cic3_code(b, ph); s16.append(fit_sndr(c, M, N)[0]); s24.append(fit_sndr(w, M, N)[0])
        amp = fit_sndr(cic3_code(b, 0)[0], M, N)[1]/2**15
        print(f"| {os.path.basename(f)[:-9]} | {ref:.1f} | {np.median(s16):.1f} | {min(s16):.1f} / {max(s16):.1f} | {np.median(s24):.1f} | {amp:.2f} |")
