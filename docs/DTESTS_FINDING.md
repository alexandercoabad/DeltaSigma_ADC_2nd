# Follow-up tests at working point D (Actions `dsm2-dtests`, 25 Dec, N = 8192, StrongARM latch, 50 pF on vcm)

Table: `results/sim2/coldfix/summary_dtests.md`. D = 16x switches, OTA core 80 um, Vref 0.3 V, input 0.15 V.

## The "lost loop" (B: 8x switches, 80 um core, Vref 0.4 V, tt/27): a solver stop, not a dead state (updated 26 Dec)
The 10.9 dB at exactly 0.2 V, bin 3, reproduced identically on a rerun and recovered with any perturbation (0.199 / 0.201 V: 83.1 / 82.3 dB; kT/C noise seeds 1 / 2: 83.1 / 83.1 dB; tone bin 5: 76.3 dB). That looked like a narrow dead state. It was an ngspice early stop: the first attempt ended at 3693 of 8322 clocks and the old script padded the rest of the record with the last value, so the deterministic "reproduction" reproduced the same stop. Rerun with a completeness check and relaxed solver settings (`RERUN_FINDING.md`) B at tt/27 gives 83.6 dB. There is no dead state and 8x switches are not unusable at tt/27.

## 8x switches with D (E)
tt/27 86.1, tt/-40 89.7, ss/-40 **65.7** dB (D with 16x: 86.9, 91.4, 83.6). 8x is enough at tt but not at ss/-40: the switch resistance hole needs 16x there.

## 2.048 MHz, D (4 kHz band, tone 750 Hz)
tt/27 87.3, tt/125 81.8, ss/125 83.3, ff/-40 89.6, tt/-40 79.6, **ss/-40 37.8** (out1 swing 2.64 Vref: the loop is lost). Five of six corners work; ss/-40 does not at 2.048 MHz.

## Reference noise 100 uV rms + kT/C (nfac 2), seed 1
tt/27 83.6, tt/125 80.1, ss/125 81.2, ff/-40 84.9, tt/-40 83.3, ss/-40 80.6 dB; no mismatched sample. Against noiseless D the cost is 1.7 to 8.1 dB (largest at tt/-40, 91.4 to 83.3); against D with kT/C alone it is 0.2 to 4.8 dB. Lowest 80.1 dB. Single seed per corner.

## Supply current (mean analog supply: OTAs, vcm replica, latch; the ideal clock pulses are not on it)
| uA | tt/27 | tt/125 | ss/125 | tt/-40 |
|---|---|---|---|---|
| earlier point (4x, 20 um, Vref 0.4 V) | 82 | 203 | 156 | 24 |
| D | 283 | 628 | 499 | 87 |

D draws 3.1 to 3.6x the current. At 1.8 V that is 0.51 mW at tt/27 and 1.13 mW at tt/125 (the extracted 1.8 V tile measured 48.6 uA, 87.5 uW). Digital and clock generator are not included.
