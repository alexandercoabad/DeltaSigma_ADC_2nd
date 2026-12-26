# 2nd-order delta-sigma ADC: current results (26 Dec 2026)

One page of figures that still stand. Older documents keep the history; where they disagree, this page and `BIN1_FINDING.md` / `RERUN_FINDING.md` win. All numbers are ngspice transistor-level, Sky130, 1.8 V, no layout, no silicon.

## Target and working point
* Target (`DESIGN_TARGETS.md`): 12 bit (about 74 dB SNDR), OSR 256, fclk 1.024 MHz, 2 kHz band, 16-bit serial output, CIC3.
* **Working point D:** 16x transmission-gate switches (nfet 8 / pfet 24 um), OTA core 80 um in both OTAs and the vcm replica, Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch.

## SNDR at D, tone bin 3, N = 8192 (dB)
| | tt/27 | tt/125 | ss/125 | ff/-40 | tt/-40 | ss/-40 |
|---|---|---|---|---|---|---|
| noiseless | 86.9 | 81.8 | 83.4 | 88.4 | 91.4 | 83.6 |
| kT/C noise, mean of 4 seeds | 85.7 | 81.3 | 82.7 | 87.7 | 88.1 | 82.7 |
| kT/C noise, worst seed | 84.2 | 80.3 | 82.2 | 86.3 | 86.5 | 81.7 |

Read these as bin-3 figures. The harness counts bins M-3..M+3 as signal, so a bin-3 tone hides bin 1 and HD2 at bin 6; strict SNDR at bin 3 is about 78 to 81 dB (older point: harness 84.2, strict 77.8). HD2 (about -81 dBc) is in band for tone bins up to 8.

## Other tone bins (window-weighted mean, `dsm2-confirm`)
| case | SNDR (dB) | strict (dB) |
|---|---|---|
| tt/27, bin 9 | 99.1 | 97.3 |
| tt/27, bin 5 | 80.7 | |
| ss/-40, bin 9 | 88.7 | 87.5 |
| tt/125, bin 9 | 96.4 | 95.5 |

The earlier 71.9 dB at bin 9 was the plain-mean artefact (`BIN1_FINDING.md`). The multi-bin run with noise (`dsm2-bins`, six corners by six bins) has not been run.

## Design variants (noiseless, bin 3, dB)
| | tt/27 | tt/125 | ss/125 | ff/-40 | tt/-40 | ss/-40 |
|---|---|---|---|---|---|---|
| A: 16x, 80 um, Vref 0.4 V | 83.8 | 77.6 | 79.3 | 85.8 | 86.2 | 60.0 |
| B: 8x, 80 um, Vref 0.4 V | 83.6 (rerun) | 77.5 | 79.2 | 85.5 | 87.4 | 49.3 |
| C: 16x, 40 um, Vref 0.4 V | 83.4 | 77.2 | 79.1 | 87.2 | 86.2 | 35.5 |
| **D: 16x, 80 um, Vref 0.3 V** | 86.9 | 81.8 | 83.4 | 88.4 | 91.4 | 83.6 |

The earlier base point (4x, 20 um, Vref 0.4 V) fails cold (tt/-40 57.1, ss/-40 36.2 dB). Cold needs both wide switches and a wide OTA core; the Vref step finishes it. Eight-times switches with D reach only 65.7 dB at ss/-40.

## Speed
D at 2.048 MHz (tone 750 Hz): tt/27 87.3, tt/125 81.8, ss/125 83.3, ff/-40 89.6, tt/-40 79.6, **ss/-40 37.8 (lost)**. Clock sweep at ss/-40: 1.024 MHz 83.6, 1.28 MHz 77.6, 1.536 MHz 35.5 dB. The limit is between 1.28 and 1.536 MHz; the cause is not known. Six fixes (160 um OTA, 32x switches, both, Vref 0.25 V, input 0.10 V) read 36.6 to 39.1 dB: none helps (`RERUN_FINDING.md`).

## Reference noise
100 uV rms reference noise plus kT/C, one seed per corner: 80.1 to 84.9 dB (lowest 80.1, tt/125).

## Supply current (mean analog, OTAs + replica + latch; clock pulses, digital and clock generator excluded)
| uA | tt/27 | tt/125 | ss/125 | tt/-40 |
|---|---|---|---|---|
| earlier point (4x, 20 um, Vref 0.4 V) | 82 | 203 | 156 | 24 |
| D | 283 | 628 | 499 | 87 |

D draws 3.1 to 3.6x the earlier current (0.51 mW at tt/27, 1.13 mW at tt/125 from 1.8 V). The 1.8 V first-order tile measured 48.6 uA.

## Corrections you may meet in older documents
* **Bin-1 spur / "bin 9 is 71.9 dB":** analysis artefact, not the circuit. Tables of `dsm2-skip`, `dsm2-ota` and `dsm2-numeric` are superseded.
* **"Dead state" of 8x switches at 0.2 V (10.9 dB):** a solver stop padded by the analysis. The same case is 83.6 dB when completed. A 27-run amplitude sweep of D found no lost loop.
* **F2 at 22.9 dB** is 39.1 dB when rerun.
* Only six runs have been rerun; screening the in-band floors of the tables found no other padded run, but a screen is not a rerun.

## What is not shown, and so what can be claimed
Not simulated: OTA and switch thermal noise beyond the kT/C injection, flicker noise, comparator noise, mismatch, real clocks, layout parasitics; the decimated 16-bit output; strict SNDR at several bins with noise. What can be said today: **12-bit-class (about 78 to 99 dB strict, depending on corner and tone bin) in transistor-level simulation at the corners and tone bins tested, before device noise, mismatch and layout.** It is not a 12-bit ADC until those are covered.

## Where to look
`BIN1_FINDING.md`, `RERUN_FINDING.md`, `COLD_SWITCH.md`, `DSWEEP_FINDING.md`, `DTESTS_FINDING.md`; `results/sim2/REEVAL.md` for re-evaluated saved streams; `sim/resndr.py`, `sim/reeval_all.py`, `sim/scan_padded.py` for the checks.
