#!/usr/bin/env python3
"""2nd-order 1-bit SC DSM behavioural loop with OTA settling and slewing (extends dsm2_explore.py).
Each integrator transfers a step dVo_req = a*(in - feedback)*Vref in volts. The OTA settles it for Tint = 0.45/fclk with
time constant tau = CL/(beta*gm) and slew rate SR = I/CL (slew first if |dVo| > SR*tau, then exponential; standard textbook large-signal model).
Also: nfac = excess thermal-noise factor on the sampled kT/C noise from the OTA's own noise (an inverter OTA, 2 devices: about 2).
ASSUMED, not measured: CL, beta, the 0.45 duty, gm and I of the OTA. Not modelled: charge injection, jitter, mismatch, 1/f noise, comparator metastability, supply and reference noise."""
import numpy as np
from math import exp
from multiprocessing import Pool
K = 1.380649e-23 * 300
FBAND = 8e3   # output-rate-sized band: fclk = OSR*FBAND. 8e3 -> 4 kHz band; set 4e3 for a 2 kHz band at the same OSR
def run(args):
    (N, OSR, Cs, gm, I, CL, beta, a1, a2, A, sat, nfac, amp, seed) = args
    rng = np.random.default_rng(seed); vref = 0.4
    fclk = OSR * FBAND; Tint = 0.45 / fclk; tau = CL / (beta * gm); SR = I / CL; srt = SR * tau
    nb = int(N / (2 * OSR)); M = int(nb * 0.1) | 1
    u = amp * np.sin(2 * np.pi * M * np.arange(N) / N)
    vn = np.sqrt(nfac * K / Cs) / vref * np.sqrt(2)
    n1 = rng.normal(0, vn, N); n2 = rng.normal(0, vn, N)
    leak = 1 - 1 / A; x1 = x2 = 0.0; y = np.empty(N)
    def settle(d):                       # d in units of Vref -> settled step, same units
        s = abs(d) * vref
        if s <= srt: o = s * (1 - exp(-Tint / tau))
        else:
            ts = (s - srt) / SR
            o = SR * Tint if ts >= Tint else s - srt * exp(-(Tint - ts) / tau)
        return (o if d >= 0 else -o) / vref
    for i in range(N):
        b = 1.0 if x2 >= 0 else -1.0; y[i] = b
        x1n = leak * x1 + settle(a1 * (u[i] - b)) + a1 * n1[i]
        x2n = leak * x2 + settle(a2 * (x1 - b)) + a2 * n2[i]
        x1 = min(max(x1n, -sat), sat); x2 = min(max(x2n, -sat), sat)
    w = np.hanning(N); S = np.abs(np.fft.rfft(y * w)) ** 2
    sig = S[M - 2:M + 3].sum(); noise = S[1:nb + 1].sum() - S[max(M - 2, 1):M + 3].sum()
    return 10 * np.log10(sig / noise)
def med(pool, N=65536, OSR=512, Cs=4e-12, gm=0.5e-3, I=36e-6, CL=5e-12, beta=0.7, a1=0.35, a2=0.5, A=117, sat=1.0, nfac=2.0, amp=0.5, seeds=3):
    return float(np.median(pool.map(run, [(N, OSR, Cs, gm, I, CL, beta, a1, a2, A, sat, nfac, amp, s) for s in range(1, seeds + 1)])))
