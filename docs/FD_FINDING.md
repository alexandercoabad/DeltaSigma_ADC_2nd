# Pseudo-differential loop (27 Dec 2026): what it fixes, what it costs, what is not shown

Simulation only. Generator `sim/dsm2_fd.py`, runner `sim/run_dsm2_fd.py`, workflows `dsm2-fd`, `dsm2-fd2`, `dsm2-fd3`. Point D (80 um OTA cores, 16x switches, 50 pF on vcm, StrongARM latch), tone bin 7 (875 Hz), input 0.15 V per side, N = 8192, kT/C on both sides + 100 uV reference noise, seed 1. SNDR is the strict definition (tone bins only as signal, window-weighted mean removed).

## Why
The single-ended loop at tt/125 has HD2 -74.1 dBc (73.7 dB strict). `dsm2-hd2c/d` showed the switches are not the source and an ideal OTA removes it (-85.9 dBc): the source is the inverter OTA's static gain nonlinearity. Longer or wider cores (`hd2e`, `hd2f`) helped by only 1-3 dB. A differential pair cancels even-order terms.

## What was built
Two copies ("p", "n") of the single-ended loop on the same inverter OTAs, driven with +vin and -vin, +Vref/-Vref fed back with opposite polarity, latch decision out2p versus out2n, one vcm replica and one 50 pF capacitor. Mismatch knobs: `mm_cs` (n-side Cs), `mm_ota` (n-side OTA width), `mm_vref`.
`cmfb = gm` adds a BEHAVIOURAL common-mode feedback: current gm x (CM(out_p, out_n) - vcm) drained from both outputs of each integrator. It is noiseless and has no area or power. It is a stand-in, not a circuit.

## Finding 1: without common-mode feedback the loop fails
`dsm2-fd`: 52.7 dB. The two sides each behave like the single-ended loop, but their common mode is a free state: the bit stream only corrects the difference, so a common-mode offset at out1 (0.1 V below vcm) integrates in integrator 2 until both outputs sit near the low rail (waveform check: out2p, out2n both average 0.2 V). The mismatched runs of `dsm2-fd` scatter (49-57 dB) and were not measurements of mismatch.

## Finding 2: the feedback must be strong
| cmfb gm (S) | strict SNDR (dB) | HD2 (dBc) | out2 on the low rail |
|---|---|---|---|
| 5e-5 | 54.8 | -60.0 | 61 % of cycles |
| 2e-4 | 62.5 | -68.6 | 51 % |
| 3e-4 | 64.7 | -76.1 | (rails not reported) |
| 1e-3 | 86.8 | -94.6 | 0 % |

## Finding 3: with 1 mS the differential loop clears 12 bits with margin everywhere tested
| run | strict SNDR (dB) | HD2 (dBc) | SNDR without HD2 (dB) | Idd (uA) |
|---|---|---|---|---|
| tt/125, matched | 86.8 | -94.6 | 87.5 | 1079 |
| single-ended control, tt/125 | 73.7 | -74.1 | 83.9 | 628 |
| ss/125 | 86.2 | -95.2 | 86.8 | 849 |
| ss/-40 (dead single-ended at 80 um in hd2f) | 86.8 | -92.2 | 88.2 | 90 |
| tt/-40 | 83.9 | -90.1 | 85.1 | 154 |
| tt/27, bin 9 | 84.9 | -94.4 | 85.4 | 486 |
| mismatch: Cs +1 % | 86.5 | -88.9 | 90.2 | 1079 |
| mismatch: Cs +3 % | 83.9 | -91.3 | 84.8 | 1079 |
| mismatch: OTA cores +2 % | 85.0 | -88.6 | 87.5 | 1098 |
| mismatch: Vref +1 % | 84.1 | -92.6 | 84.8 | 1079 |
| input 0.25 V, differential | 91.8 | -100.4 | 92.5 | 1079 |
| input 0.25 V, single-ended control | 69.1 | -69.2 | 89.1 | 628 |

Reading: HD2 is at or below -88.6 dBc in every differential run, 15-20 dB below the single-ended loop; the loop survives ss/-40; 1-3 % one-at-a-time mismatch costs 0-3 dB. At 0.25 V the single-ended loop falls to 69.1 dB (HD2 -69.2 dBc) while the differential one gives 91.8 dB.

## What this does not show
- The common-mode feedback is an ideal 1 mS current source (as strong as 1 kOhm to vcm for the common mode). 3e-4 S is not enough, so a real circuit needs a strong, fast loop; that circuit (and its noise, power and area) is not designed.
- Supply current is 1.7x at tt/125 (1079 vs 628 uA); area is about twice the single-ended core plus the CMFB.
- Mismatch is deterministic, one parameter at a time, 1-3 %: not a Monte Carlo and no device-level mismatch, charge-injection or clock-skew asymmetry between the halves.
- One seed per run; device noise and layout parasitics are not modelled. The first solver attempt stopped early in some runs and the retry ladder completed them (records complete).
- The layout done so far (`layout_pointD`) is single-ended; a differential version needs two OTAs, a matched layout and the CMFB.
