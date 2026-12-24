#!/usr/bin/env python3
"""Find single-sample glitches in a saved bit stream (*_bits.npy from sim/run_dsm2.py).
A one-sample error is a spectral impulse: a flat magnitude and a perfectly linear phase over many bins. This script
  1. fits the phase slope over bins K0..K1 (default 20..60) and reports the sample position and the phase residual,
  2. tries every single-bit flip analytically and reports the best SNDR gain.
usage: python3 sim/find_glitch.py run_bits.npy [M=3] [nb=16] [K0 K1]"""
import sys, numpy as np
def sndr_from(X, M, nb):
    P = np.abs(X) ** 2; P[0] = 0; sig = P[M - 3:M + 4].sum(); noise = P[1:nb + 1].sum() - P[M - 3:min(M + 3, nb) + 1].sum()
    return 10 * np.log10(sig / noise)
def analyse(b, M=3, nb=16, K0=20, K1=60):
    b = np.asarray(b, float); N = len(b); w = np.hanning(N + 1)[:-1]; X = np.fft.rfft((b - b.mean()) * w); k = np.arange(N // 2 + 1)
    kk = np.arange(K0, K1); ph = np.unwrap(np.angle(X[kk])); p = np.polyfit(kk, ph, 1)
    pos = (-p[0] * N / (2 * np.pi)) % N; resid = float((ph - np.polyval(p, kk)).std())
    base = sndr_from(X, M, nb)
    gains = np.array([sndr_from(X - 2 * b[i] * w[i] * np.exp(-2j * np.pi * k * i / N), M, nb) for i in range(N)])
    j = int(np.argmax(gains))
    return dict(SNDR_as_run=round(float(base), 1), impulse_position_from_phase=round(float(pos), 1), phase_residual_rad=round(resid, 3),
                best_single_flip_sample=j, SNDR_after_flip=round(float(gains[j]), 1), gain_dB=round(float(gains[j] - base), 1),
                glitch_like=bool(resid < 0.15 and gains[j] - base > 3))
if __name__ == '__main__':
    a = sys.argv[1:]; M = int(a[1]) if len(a) > 1 else 3; nb = int(a[2]) if len(a) > 2 else 16
    K0, K1 = (int(a[3]), int(a[4])) if len(a) > 4 else (20, 60)
    print(a[0].split('/')[-1], analyse(np.load(a[0]), M, nb, K0, K1))
