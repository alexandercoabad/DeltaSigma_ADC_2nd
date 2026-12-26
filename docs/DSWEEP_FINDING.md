# Dead-state sweep, tone bins, 2.048 MHz at ss/-40 (Actions `dsm2-dsweep`, 25 Dec)

Table: `results/sim2/coldfix/summary_dsweep.md`. D = 16x switches, OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch, noiseless, N = 8192.

## Dead states: none found at bin 3
Input amplitude 0.145 to 0.155 V (8 values), tone bin 3: tt/27 86.7 to 87.6 dB, tt/125 81.2 to 81.9 dB, ss/-40 81.2 to 84.3 dB (27 runs with the three bin runs excluded). No run is lost. The 8x-switch "dead state" (10.9 dB at exactly 0.2 V) was a solver stop (`RERUN_FINDING.md`), so there was no dead state to look for; 27 runs at one tone bin are a small sample.

## Tone bin matters (resolved 26 Dec: analysis artefact, see `BIN1_FINDING.md`; the values below are the old plain-mean ones)
D at tt/27, amplitude 0.15 V: bin 3 about 87 dB, **bin 5 75.2, bin 7 75.4, bin 9 71.9 dB**. Bin 9 is below the 74 dB target. HD2 is -80 to -82 dBc and HD3 -84 to -90 dBc, and the harmonics of these tones lie outside the 2 kHz band at bins 7 and 9, so they do not explain it: the loss is in-band spurs or a raised floor. A plain numpy model of the ideal 2nd-order loop with the same coefficients (a1 0.35, a2 0.5, input 0.5 of full scale, same Hann SNDR) gives 89 to 104 dB at bins 3, 5, 7, 9 over three phases and two delay variants, so the bin dependence comes from the circuit. All corner, noise and supply results for D so far are at bin 3.
Next: the spectrum (`*_P.npy`) of `bin9_tt_27` (spurs or floor); then D at bins 5 to 13 over the corners.

## 2.048 MHz at ss/-40 stays lost (confirmed with complete records, `RERUN_FINDING.md`: F0 37.8, F3 38.4, 1.536 MHz 35.5; F2 moves from 22.9 to 39.1 dB)
F0 D 37.8, F1 core 160 um 36.6, F2 32x switches 22.9, F3 160 um and 32x 38.4, F4 Vref 0.25 V 37.3, F5 160 um and Vref 0.25 V 37.5, F6 input 0.10 V 38.5 dB. None helps, so it is not OTA drive, switch resistance or signal swing (out1 swing 2.4 to 2.8 Vref in all). Clock sweep, D: 1.024 MHz 83.6, 1.28 MHz 77.6, 1.536 MHz 35.5 dB. The limit is between 1.28 and 1.536 MHz; the cause is not known. Power of the 160 um core at 2.048 MHz: 477 uA (tt/27), 972 uA (tt/125); SNDR there 88.1 and 82.9 dB.
