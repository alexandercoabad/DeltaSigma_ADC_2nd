# 3.3 V loop: OTA noise, small capacitors and mismatch (dsm2-v33n and dsm2-v33m, 28 Dec 2026)

Output = python model of the CIC3 (16-bit word, median of 16 phases), target 74 dB. Single seed per row. Strict = in-band bins only.

## dsm2-v33n: OTA noise in the loop (nominal caps, vcm 50 pF, 0.25 V per side, bin 5)
| row | corner | strict (dB) | output (dB) |
|---|---|---|---|
| no OTA noise (control) | ss/-40 2.97 V | 85.6 | 90.1 |
| ota_vn=1, seed 1 | ss/-40 2.97 V | 83.9 | 88.1 |
| ota_vn=1, seed 2 | ss/-40 2.97 V | 86.7 | 91.1 |
| ota_vn=2 (4x noise power) | ss/-40 2.97 V | 82.9 | 86.8 |
| ota_vn=1, 0.15 V per side | ss/-40 2.97 V | 84.0 | 83.6 |
| ota_vn=2 | tt/125 3.3 V | 85.1 | 86.3 |
| ota_vn=1 | ff/-40 3.63 V | 85.4 | 87.9 |
| ota_vn=1, seeds 1 and 2; tt/27; ss/125 | | solver stop | |
The workflow's own test: a drop of more than 6 dB from the control means OTA noise limits the loop. The largest drop is 3.3 dB (ss/-40, ota_vn=2, output 90.1 to 86.8; strict 2.7 dB). Seed to seed the output moves 3 dB (88.1 against 91.1), which is the size of the effect, so no more can be read from one seed. ff/-40 3.63 V, one of the two corners that stopped in dsm2-v33, finished here: 87.9 dB.

## dsm2-v33m: small loop capacitors, vcm 10 pF, OTA noise on, random mismatch (ss/-40 C 2.97 V only)
C = loop caps x0.5 (Cs1 1.75, Ci1 5, Cs2 1, Ci2 2 pF). E = x0.25 (0.875, 2.5, 0.5, 1 pF). Mismatch sigmas (1.8 V values carried over, sqrt(C) scaled): mm_cs 1.41 % (C) or 2.0 % (E), mm_ota 2 %, mm_vref 0.5 %, lat_vos 10 mV.
| row | strict (dB) | output (dB) |
|---|---|---|
| C, noise only | 87.0 | 88.8 |
| C, draw 2 | 84.2 | 88.0 |
| E, noise only | 85.1 | 87.8 |
| E, draw 2 | 83.3 | 86.8 |
| E, draw 3 | 83.4 | 84.5 |
| C draws 1 and 3, E draw 1 | solver stop | |
| all 6 rows at tt/125 3.3 V (C and E, draws 1 to 3) | solver stop | |
HD2 -93 to -100 dBc, HD3 -85.6 to -88.1 dBc, out1 and out2 stay between 0.99 and 1.76 V (no clipping). Current 634 uA (622 to 632 with mismatch).

## What this supports
At ss/-40 C 2.97 V and 0.25 V per side, the loop with the capacitors at a quarter of the 1.8 V values (about 4.9 pF of loop capacitor per side against 19.5 pF, vcm 10 pF against 50 pF), OTA noise at the static estimate and one or two mismatch draws, gives 84.5 to 88.8 dB at the decimated output: at least 10 dB above 74 dB. On those rows, shrinking the capacitors costs about 1 to 3 dB.
## What it does not support
- Only one corner: ss/-40 C. Every tt/125 small-capacitor job (6 of 6) stopped, and with OTA noise on, tt/125 nominal finished in 1 of 3 and tt/27 and ss/125 in none. The warm corners therefore have no small-capacitor result at all. Nominal-capacitor tt/125 without OTA noise (dsm2-v33) did finish at 88.0 dB.
- Two draws of three at E and one of three at C finished. That is a screen of mismatch, not a yield. The mismatch sigmas are not 3.3 V extractions.
- OTA noise is the one-value-per-clock model with a 5-point PSD; the workflow itself says within 3 dB of 74 is marginal. Here the margin is 10 dB or more.
- The 16 solver stops are 'timestep too small' at random clock numbers (400 to 8,170 of 8,322) on all four retry settings, as in dsm2-v33. This is the simulator, not evidence about the circuit. It hits warm corners and noise-injected runs more often.

## Next
1. The control for the warm-corner stops: dsm2-v33c (same small caps, no OTA noise, no mismatch) at tt/125. If it finishes, the injected noise or the mismatch parameters cause the stops; if it also stops, it is the thick-oxide warm corner with small caps. Send its summary.
2. If it is the noise injection: the fix is in `sim/run_dsm2_fd_vn.py` (noise source in series with the gate, one value per clock). Send that file and `sim/ota_noise_psd.py` and I will look at the source edge rate and a shunt on the noise node.
3. Then wave 2 as in V33_PLAN.md with E or C: warm corners, more mismatch draws, CIC3 RTL check, floorplan.
