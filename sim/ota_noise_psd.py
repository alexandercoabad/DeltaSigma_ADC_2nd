"""Input-referred OTA noise for the 3.3 V loop as a transient stand-in (28 Dec 2026).
ngspice transient has no MOS noise, so each of the four main OTAs (integrator 1 and 2, p and n side) gets a series voltage source at its gate that holds one value per clock
(as the kT/C stand-ins in dsm2_fd.py), drawn from a coloured Gaussian sequence whose one-sided PSD is the small-signal .noise result of ONE self-biased stage (sim/v33_noise.py, L 2 um, WN 16, WP 64 um,
that is OTA_SCALE 0.5), interpolated log-log between 100 Hz, 1 kHz, 10 kHz, 100 kHz, 1 MHz and extended below 100 Hz with the slope of the first segment (1/f-like, about f^-0.45 in amplitude).
Not modelled: the folding of the wide-band thermal noise (about 3 % of the in-band power at 1 kHz by hand estimate), CMFB-inverter noise (cm_vn exists for that), switch noise (in nfac), the OTA's noise during the sampling phase being different from the integrating phase,
the correlation between the two sides (independent here). It is a sensitivity source, not a noise model of the circuit."""
import numpy as np
F = np.array([100.0, 1e3, 1e4, 1e5, 1e6])
TAB = {   # nV/sqrt(Hz) at F, from the v33b noise job (one stage, static .noise); key = (corner, temperature class)
    ('ss', 'cold'): [286.9, 103.1, 37.2, 13.7, 5.8], ('ss', 'hot'): [344.6, 123.9, 44.8, 16.8, 7.7],
    ('tt', 'cold'): [302.7, 108.8, 39.2, 14.4, 6.1], ('tt', 'hot'): [337.4, 121.3, 43.8, 16.2, 7.1],
    ('ff', 'cold'): [324.1, 116.5, 42.0, 15.5, 6.6], ('ff', 'hot'): [324.1, 116.5, 42.0, 15.5, 6.6]}
def table(corner, temp):
    """cold = below 50 C; measured: ss/-40, tt/27 (stand-in for tt/-40); ff only at 125 C (used for ff/-40 as well: thermal part would be lower cold, 1/f part similar)"""
    return np.array(TAB[(corner, 'cold' if temp < 50 else 'hot')]) * 1e-9
def psd(f, tab):
    lf, lt = np.log(F), np.log(tab); f = np.maximum(f, 1e-3)
    sl = (lt[1] - lt[0]) / (lf[1] - lf[0])
    out = np.where(f < F[0], lt[0] + sl*(np.log(f) - lf[0]), np.interp(np.log(f), lf, lt))
    return np.exp(out)**2                                           # V^2/Hz, one-sided
def sequence(ncyc, corner, temp, fclk=1.024e6, scale=1.0, seed=1, ngen=1 << 20):
    """ncyc values, one per clock, rms-consistent with the PSD above (a random segment of a 2^20-point sequence, so f >= about 1 Hz is represented)"""
    rng = np.random.default_rng(seed); f = np.arange(ngen//2 + 1)*fclk/ngen
    S = psd(f, table(corner, temp)); S[0] = 0.0
    X = np.sqrt(S*fclk*ngen/2) * (rng.normal(size=f.size) + 1j*rng.normal(size=f.size)) / np.sqrt(2)
    X[-1] = X[-1].real*np.sqrt(2)
    x = np.fft.irfft(X, ngen)
    i0 = int(rng.integers(0, ngen - ncyc)); return scale*x[i0:i0 + ncyc]
if __name__ == "__main__":     # self-check: integrated in-band rms against the .noise numbers (ss/-40: 7.7 uV for 1 Hz to 2 kHz)
    from math import sqrt
    for c, t in (('ss', -40), ('tt', 125)):
        tab = table(c, t); ff = np.logspace(0, np.log10(2000), 4000); r1 = sqrt(np.trapezoid(psd(ff, tab), ff))
        ff2 = np.logspace(0, np.log10(512e3), 8000); r2 = sqrt(np.trapezoid(psd(ff2, tab), ff2))
        x = np.concatenate([sequence(8322, c, t, seed=s) for s in range(1, 41)]); print(f"{c}/{t}: model rms 1 Hz-2 kHz {r1*1e6:.2f} uV, 1 Hz-512 kHz {r2*1e6:.2f} uV; sampled sequence rms per clock {x.std()*1e6:.2f} uV (40 records)")
        # in-band power of 8192-clock records with a Hann window and the fit used for the metric (bins 1..16)
        ib = []
        for s in range(1, 41):
            y = sequence(8322, c, t, seed=s)[130:130+8192]; w = np.hanning(8193)[:-1]; P = np.abs(np.fft.rfft((y - (y*w).sum()/w.sum())*w))**2
            ib.append(P[1:17].sum()/ (w**2).sum() * 2 / 8192 * 1.0)
        print(f"   record in-band (bins 1..16) rms {sqrt(np.mean(ib))*1e6:.2f} uV (Hann-windowed periodogram, mean of 40; the 1/f content below bin 1 (125 Hz) is not in this number)")
