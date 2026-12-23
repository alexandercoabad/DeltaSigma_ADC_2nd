#!/usr/bin/env python3
"""Behavioural exploration for a 2nd-order 1-bit SC delta-sigma ADC aiming at about 90 dB in a 4 kHz band.
Extends dsm2_behav.py (same loop, same units: everything normalised to Vref) with:
  diff  : fully differential input and reference. Signal swing doubles (Vref_diff = 2 x 0.4 V) and the sampled kT/C noise of both halves adds, so the net is +3 dB over single-ended at the same Cs.
  sref  : white reference/supply noise, rms in volts per clock on the feedback (same noise on both integrators, no PSRR filtering).
  A, sat, a1, a2, Cs, OSR, amp as in dsm2_behav.py.
Not modelled: OTA settling and slew, charge injection, clock jitter, comparator hysteresis, 1/f noise, mismatch, input/reference source noise, anything of the digital side."""
import sys, numpy as np
from multiprocessing import Pool
K = 1.380649e-23 * 300
def run(args):
    (N, OSR, Cs, diff, sref, A, sat, a1, a2, amp, seed) = args
    rng = np.random.default_rng(seed)
    vref = 0.8 if diff else 0.4
    nb = int(N / (2 * OSR)); M = int(nb * 0.1) | 1
    n = np.arange(N); u = amp * np.sin(2 * np.pi * M * n / N)
    vn = np.sqrt(K / (Cs / 2 if diff else Cs)) / vref * np.sqrt(2)   # diff: both halves add
    rn = rng.normal(0, sref / vref, N) if sref > 0 else np.zeros(N)
    n1 = rng.normal(0, vn, N); n2 = rng.normal(0, vn, N)
    leak = 1 - 1 / A; x1 = x2 = 0.0; y = np.empty(N)
    for i in range(N):
        b = 1.0 if x2 >= 0 else -1.0; y[i] = b; bf = b * (1 + rn[i])
        x1n = leak * x1 + a1 * (u[i] - bf) + a1 * n1[i]
        x2n = leak * x2 + a2 * (x1 - bf) + a2 * n2[i]
        x1 = min(max(x1n, -sat), sat); x2 = min(max(x2n, -sat), sat)
    w = np.hanning(N); S = np.abs(np.fft.rfft(y * w)) ** 2
    sig = S[M - 2:M + 3].sum(); noise = S[1:nb + 1].sum() - S[max(M - 2, 1):M + 3].sum()
    return 10 * np.log10(sig / noise)
def med(pool, N, OSR, Cs=4e-12, diff=False, sref=0.0, A=117, sat=1.5, a1=0.5, a2=0.5, amp=0.5, seeds=3):
    return float(np.median(pool.map(run, [(N, OSR, Cs, diff, sref, A, sat, a1, a2, amp, s) for s in range(1, seeds + 1)])))
