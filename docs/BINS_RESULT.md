# Working point D over six corners and six tone bins, with noise (dsm2-bins, 26 Dec 2026)

D = 16x switches, OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch. kT/C noise (nfac 2) plus 100 uV rms reference noise, **one seed**, N = 8192. Strict SNDR: only the tone's three bins are signal, everything else in 0 to 2 kHz (harmonics included) is noise. Target 74 dB.

## Strict SNDR (dB)

| corner | bin 3 | bin 5 | bin 7 | bin 9 | bin 11 | bin 13 | min |
|---|---|---|---|---|---|---|---|
| ff/-40 | 81.3 | 80.7 | 81.7 | 83.4 | 86.3 | 82.8 | 80.7 |
| ss/-40 | 76.7 | 77.8 | **84.2** * | 84.9 | 83.8 | 83.3 | 76.7 |
| ss/125 | 76.1 | 76.4 | 75.0 | 81.8 | 83.7 | 83.1 | 75.0 |
| tt/-40 | 82.5 | 81.1 | 84.0 | 81.8 | 82.2 | 86.4 | 81.1 |
| tt/125 | 75.6 | 73.8 | 73.7 | 82.7 | 85.2 | 85.4 | 73.7 |
| tt/27 | 80.4 | 81.1 | 79.1 | 83.4 | 83.5 | 84.1 | 79.1 |

Overall minimum 73.7 dB (tt/125, bin 7); next 73.8 dB (tt/125, bin 5) and 75.0 dB (ss/125, bin 7). Runs with mismatched samples (bit != feedback): none.

\* **One cell replaced.** The `dsm2-bins` run printed -5.1 dB for ss/-40, bin 7. That run used a `run_dsm2.py` without the retry ladder: the JSON has no `sim_attempts`, the bit stream ends in 4337 identical bits, and bin 1 reads +2 dBc. It is the known solver stop at clock 3983 of 8322 (`RERUN_FINDING.md`). The value 84.2 dB is the same case (same corner, bin, seed 1 and settings) completed by `dsm2-ss40fix` with `itl4=100 gmin=1e-11`. It is not from a rerun of `dsm2-bins` itself.

## Bin 1 (dBc relative to the tone)
-91 to -112 dBc in every cell except the padded one: the bin-1 fix holds.

## What limits the low tone bins
Tone bins up to 8 have their second harmonic in the 2 kHz band. In the saved runs HD2 is 88 to 93 percent of the in-band noise power:

| run | strict SNDR | HD2 | SNDR without HD2 |
|---|---|---|---|
| tt/27, bin 7 | 79.1 dB | -79.6 dBc | 89.2 dB |
| tt/125, bin 7 | 73.7 dB | -74.1 dBc | 83.9 dB |
| tt/125, bin 5 | 73.8 dB | -74.5 dBc | 82.8 dB |
| ss/125, bin 7 | 75.0 dB | -75.3 dBc | 86.3 dB |

`dsm2-hd2` (tt/125, bin 7): input 0.15 / 0.10 / 0.075 / 0.05 V gives HD2 -74.1 / -77.2 / -81.1 / -83.6 dBc and strict SNDR 73.7 / 76.4 / 77.5 / 78.1 dB. HD2 follows the amplitude as 20 log10 of the ratio (3.1 dB measured against 3.5 predicted for 0.15 to 0.10 V, 9.5 against 9.5 for 0.15 to 0.05 V): it is second-order distortion of the signal, not a fixed spur. The mechanism is not yet identified (`dsm2-hd2b` tests OTA drive, switch width and settling window).

## What can be said
At five of six corners the loop is at or above 74 dB over all six tone bins. At tt/125 it is at the target for tone bins 5 and 7 (73.8 and 73.7 dB, single seed, 0.2 to 0.3 dB short), and ss/125 is 1 to 2 dB above it. That is **at the target, not a margin**, with one seed per cell and a seed spread of 1 to 3 dB. Bins 9 to 13 sit 8 to 12 dB above target at every corner. Not covered: device and flicker noise, mismatch, layout, the decimated output.
