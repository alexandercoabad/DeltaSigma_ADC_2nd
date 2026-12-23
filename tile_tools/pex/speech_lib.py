"""Speech-like multitone for the voice-band test (numpy only, so it can be tested without a simulator).
Eight tones at bins 2 3 5 7 8 10 12 13 (500 to 3250 Hz at fclk 1.024 MHz, N 4096), fixed random phases, equal amplitudes.
Level L is the RMS of the sum, in dB below the RMS of a full-scale sine (0.4 V peak): L = 12 means 0.4/sqrt(2)*10^(-12/20) = 71 mV RMS.
Speech has a crest factor of about 12 dB and spends most of its time 20 to 30 dB below its peaks, so levels 12, 20 and 30 are meant as loud, normal and quiet speech."""
import numpy as np
BINS = [2, 3, 5, 7, 8, 10, 12, 13]
def stimulus(L, seed=1):
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 2 * np.pi, len(BINS))
    rms = 0.4 / np.sqrt(2) * 10 ** (-L / 20); a = rms * np.sqrt(2 / len(BINS))
    return a, ph
def expr(L, fclk=1.024e6, N=4096, seed=1):
    a, ph = stimulus(L, seed)
    return ' + '.join('%.6g*sin(2*3.14159265358979*%.9g*time + %.6f)' % (a, k * fclk / N, p) for k, p in zip(BINS, ph))
def crest_dB(L, N=4096, seed=1):
    a, ph = stimulus(L, seed); n = np.arange(N * 4) / (N * 4)
    x = sum(a * np.sin(2 * np.pi * k * (np.arange(N * 4) / N) + p) for k, p in zip(BINS, ph))
    return float(20 * np.log10(np.abs(x).max() / x.std())), float(np.abs(x).max())
def metrics(b, N=4096, osr=128, skip_bins=()):
    """b: +-1 bit stream, N long, coherent. Least-squares fit of the eight tones, SNDR = fitted power / in-band power of the residual (noise, distortion and intermodulation outside the fitted bins; distortion landing on a tone bin counts as signal)."""
    n = np.arange(N); cols = []
    for k in BINS: cols += [np.sin(2 * np.pi * k * n / N), np.cos(2 * np.pi * k * n / N)]
    X = np.array(cols).T; c, *_ = np.linalg.lstsq(X, b - b.mean(), rcond=None); r = b - b.mean() - X @ c
    sig = float((c ** 2).sum() / 2); w = np.hanning(N); P = np.abs(np.fft.rfft(r * w)) ** 2; P[0] = 0
    pw = lambda lo, hi: float(2 * P[lo:hi + 1].sum() / (N * (w ** 2).sum()))
    nb = N // (2 * osr)
    return dict(sig_power=sig, SNDR_4k_dB=float(10 * np.log10(sig / pw(1, nb))), SNDR_voice_dB=float(10 * np.log10(sig / pw(1, 14))),
                rms_dBFS_bits=float(10 * np.log10(sig / 1.0)), noise_per_bin_dB=[float(10 * np.log10(pw(k, k) + 1e-30)) for k in range(1, nb + 1)])
