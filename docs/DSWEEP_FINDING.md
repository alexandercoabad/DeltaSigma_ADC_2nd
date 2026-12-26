# Dead-state sweep, tone bins, 2.048 MHz at ss/-40 (Actions `dsm2-dsweep`, 25 Dec)

Table: `results/sim2/coldfix/summary_dsweep.md`. D = 16x switches, OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch, noiseless, N = 8192.

## Dead states: none found at bin 3
Input amplitude 0.145 to 0.155 V (8 values), tone bin 3: tt/27 86.7 to 87.6 dB, tt/125 81.2 to 81.9 dB, ss/-40 81.2 to 84.3 dB (27 runs with the three bin runs excluded). No run is lost. The 8x-switch "dead state" (10.9 dB at exactly 0.2 V) was a solver stop, not a state of the loop (`RERUN_FINDING.md`): rerun to completion it reads 83.6 dB. That the sweep found nothing is therefore expected; it is still only one tone bin.

## Tone bin matters: resolved, it was the analysis (26 Dec)
The earlier numbers for D at tt/27, amplitude 0.15 V (bin 3 about 87 dB, **bin 5 75.2, bin 7 75.4, bin 9 71.9 dB**) used the plain mean before the Hann window, which leaves a DC term that lands in bin 1 (`BIN1_FINDING.md`). With the window-weighted mean the saved bin-9 stream gives 97.3 dB strict, and `dsm2-confirm` re-simulated four cases: bin 9 tt/27 99.1 dB, bin 5 tt/27 80.7 dB, bin 9 ss/-40 88.7 dB, bin 9 tt/125 96.4 dB. HD2 (-80 to -82 dBc) is in band for tone bins up to 8, which caps strict SNDR at about 78 to 81 dB for bins 3, 5 and 7. The comparison with a plain numpy model (89 to 104 dB) is withdrawn: its bit stream repeats with the tone, so it has no edge term and says nothing about noise. All corner, noise and supply results for D are still at bin 3; the multi-bin noisy run (`dsm2-bins`) has not been run.

## 2.048 MHz at ss/-40 stays lost
F0 D 37.8, F1 core 160 um 36.6, F2 32x switches 39.1 (22.9 in the first run, which stopped early; rerun 26 Dec), F3 160 um and 32x 38.4, F4 Vref 0.25 V 37.3, F5 160 um and Vref 0.25 V 37.5, F6 input 0.10 V 38.5 dB. None helps (36.6 to 39.1 dB after the rerun), so it is not OTA drive, switch resistance or signal swing (out1 swing 2.4 to 2.8 Vref in all). Clock sweep, D: 1.024 MHz 83.6, 1.28 MHz 77.6, 1.536 MHz 35.5 dB. The limit is between 1.28 and 1.536 MHz; the cause is not known. Power of the 160 um core at 2.048 MHz: 477 uA (tt/27), 972 uA (tt/125); SNDR there 88.1 and 82.9 dB.
