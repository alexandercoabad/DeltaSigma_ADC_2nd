#!/usr/bin/env python3
"""Behavioural sketch: SNDR of a 1-bit switched-capacitor delta-sigma loop against integrator (OTA) DC gain, 1st and 2nd order.
Not a circuit simulation: it has kT/C noise, finite-gain leakage and integrator saturation only (no charge injection, no comparator metastability, no settling).
The 2nd-order loop is the one in dsm2_behav.py (a1 = a2 = 0.5, integrator limit +-1.5 Vref); the 1st-order loop is the same code with the second integrator removed.
Gains tried: 13, 18, 24 (self-biased Sky130 standard-cell inverters at FF, TT, SS: measured 13.4 / 18.5 / 24.1), 30, 100 and 117 (the custom 20/20 um L 0.5 OTA at TT, 41 dB), and infinity.
Measured by ngspice DC sweep, 1.8 V: standard-cell inverters inv_1..inv_16 and clkinv_4: trip point 0.76-0.84 V, max |dVout/dVin| 13 to 24; custom OTA: trip 0.67 V, gain 107 (FF) / 117 (TT) / 125 (SS).
Median of SEEDS seeds, N-point Hann FFT, 4 kHz band (OSR 128), tone at about 10 % of the band, amplitude 0.5 Vref (-6 dBFS).
With 3 seeds the 1st-order numbers move by several dB from run to run (the loop is chaotic: 59.6 dB at gain 100 but 55.1 dB at 117 below), so read them as +-4 dB.
usage: python3 dsm_gain_sketch.py [N=32768] [seeds=3]      (about 1 min at the defaults)"""
import sys
import numpy as np

K = 1.380649e-23 * 300


def run(order, N=2**15, amp=0.5, a1=0.5, a2=0.5, A=1e9, Cs=2e-12, vref=0.4, sat=1.5, offset=0.0, seed=1, OSR=128):
    rng = np.random.default_rng(seed)
    M = int(N / (2 * OSR) * 0.1) | 1
    n = np.arange(N); u = amp * np.sin(2 * np.pi * M * n / N)
    vn = np.sqrt(K / Cs) / vref * np.sqrt(2)          # kT/C of the sample and reference phases
    leak = 1 - 1 / A; x1 = x2 = 0.0; y = np.empty(N)
    for i in range(N):
        b = 1.0 if (x2 if order == 2 else x1) + offset >= 0 else -1.0
        y[i] = b
        x1n = leak * x1 + a1 * (u[i] - b) + a1 * rng.normal(0, vn)
        if order == 2:
            x2n = leak * x2 + a2 * (x1 - b) + a2 * rng.normal(0, vn); x2 = np.clip(x2n, -sat, sat)
        x1 = np.clip(x1n, -sat, sat)
    w = np.hanning(N); S = np.abs(np.fft.rfft(y * w)) ** 2
    nb = int(N / (2 * OSR)); sig = S[M - 2:M + 3].sum()
    noise = S[1:nb + 1].sum() - S[max(M - 2, 1):M + 3].sum()
    return 10 * np.log10(sig / noise)


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2**15; seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    gains = (13, 18, 24, 30, 100, 117, 1e9)
    print('N = %d, median of %d seeds, SNDR in dB, -6 dBFS tone, OSR 128' % (N, seeds))
    print('%-12s %8s %8s' % ('DC gain', '1st', '2nd'))
    for A in gains:
        r = [np.median([run(o, N=N, A=A, seed=s) for s in range(1, seeds + 1)]) for o in (1, 2)]
        print('%-12s %8.1f %8.1f' % (('%g (%.0f dB)' % (A, 20 * np.log10(A))) if A < 1e8 else 'infinite', r[0], r[1]))
