# Figures of merit (simulation estimates, 26 Dec 2026)

Two standard figures, computed from numbers already in this repository. They are estimates from simulation, not measurements, and the power is the analog supply only.

* **Walden:** FoM_W = P / (2 * BW * 2^ENOB), in pJ per conversion step, with ENOB = (SNDR - 1.76) / 6.02. Lower is better.
* **Schreier:** FoM_S = SNDR + 10 log10(BW / P), in dB. Higher is better.

| design and case | P (uW) | BW (Hz) | SNDR (dB) | ENOB | Walden (pJ/step) | Schreier (dB) |
|---|---|---|---|---|---|---|
| 2nd order D, tt/27, strict bin 3 (HD2-limited) | 509 | 2000 | 78.0 | 12.66 | 19.6 | 143.9 |
| 2nd order D, tt/27, noiseless harness bin 3 | 509 | 2000 | 86.9 | 14.14 | 7.0 | 152.8 |
| 2nd order D, tt/27, bin 9 strict (re-sim) | 509 | 2000 | 97.3 | 15.87 | 2.1 | 163.2 |
| 2nd order D, tt/125, worst noisy run, bin 3 harness | 1130 | 2000 | 80.3 | 13.05 | 33.4 | 142.8 |
| 2nd order D, tt/125, bin 9 strict (re-sim) | 1130 | 2000 | 95.5 | 15.57 | 5.8 | 158.0 |
| 1st order tile, extracted layout mean (12 cases) | 87 | 4000 | 60.7 | 9.79 | 12.3 | 137.3 |
| 1st order tile, extracted layout minimum | 87 | 4000 | 47.0 | 7.51 | 59.8 | 123.6 |
| 1st order tile, schematic TT | 89 | 4000 | 60.0 | 9.67 | 13.6 | 136.5 |

Where the inputs come from
* **Power.** Mean analog supply current times 1.8 V: 283 uA at tt/27 and 628 uA at tt/125 for working point D (OTAs, vcm replica, latch; `docs/DTESTS_FINDING.md`); 48.6 uA for the extracted 1.8 V tile and 49.5 uA for its schematic (paper `v1paper`). **Excluded:** the clock generator, the digital decimator, reference and bias generation, pads. A full-chip figure would be higher.
* **Bandwidth.** 2 kHz for the 2nd-order design (OSR 256), 4 kHz for the 1.8 V tile (OSR 128).
* **SNDR.** The 2nd-order rows use three different definitions on purpose, so the spread is visible: 78 dB is the roughly HD2-limited strict figure at tone bin 3, 86.9 dB is the noiseless bin-3 harness figure (counts bins 0 to 6 as signal), and 97.3 / 95.5 dB are strict re-simulated bin-9 figures (`docs/BIN1_FINDING.md`, `dsm2-confirm`). The 80.3 dB row is the worst noisy run at tt/125, bin 3, harness definition. The 1.8 V rows use the window-weighted evaluation of the 12 extracted layout runs (harmonics in band counted as noise, tone window M-3..M+3 as signal): mean 60.7, minimum 47.0 dB.

Reading it
* The 2nd-order design lands at about 144 dB (Schreier) if you take the bin-3 strict number, and higher at bin 9. Which number to quote depends on which tone bin is representative; the honest statement is a range, and the noisy multi-bin run (`dsm2-bins`) is what should fix it.
* Working point D costs about 3 times the current of the earlier point. It adds about 4 dB at the hot corners (tt/125 77.9 to 81.8 dB) and tens of dB at the cold ones (tt/-40 57.1 to 91.4, ss/-40 36.2 to 83.6 dB), so it is what makes the cold corners work at all. At tt/125 the power more than doubles.
* The 1.8 V first-order tile has the better Walden number only if its mean is quoted; its minimum case (47 dB) is much worse. Its FoM is limited by architecture (first order, 1 bit).
* Not done: a comparison against published converters. Use a current ADC survey and the same definitions, at similar bandwidth, before putting any ranking in the paper.
* Not included: noise sources that are not modelled (device and flicker noise, mismatch), which would lower SNDR and so worsen both figures.
