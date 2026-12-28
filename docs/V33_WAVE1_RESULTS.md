# 3.3 V loop: dsm2-v33b and dsm2-v33c results (28 Dec 2026)

Output = python model of the CIC3 (16-bit word, median of 16 phases), target 74 dB. One run per row unless the name says seed.

## dsm2-v33c: how small can the capacitors get (no OTA noise, no mismatch; all 10 jobs finished)
Sets: A vcm 10 pF; B vcm 5 pF; C loop caps x0.5 + vcm 10; D loop caps x0.5 + vcm 5; E loop caps x0.25 + vcm 10.
| set | ss/-40 2.97 V strict / output (dB) | tt/125 3.3 V strict / output (dB) |
|---|---|---|
| A | 83.3 / 88.2 | 83.7 / 88.8 |
| B | 84.7 / 88.1 | 83.4 / 88.9 |
| C | 84.1 / 88.0 | 82.7 / 88.0 |
| D | 84.2 / 88.3 | 83.6 / 88.1 |
| E | 86.3 / 89.7 | 80.9 / 87.2 |
Nominal capacitors with vcm 50 pF gave 85.6 / 90.1 (ss/-40) and 83.9 / 88.0 (tt/125) in dsm2-v33. Down to vcm 5 pF and loop caps at a quarter, the output stays within 1 to 3 dB of that and 13 dB above 74. HD2 -94 to -104 dBc, HD3 -82 to -88 dBc, swing 0.89 to 1.01 of Vref, no clipping. E at tt/125 is the lowest strict value (80.9). The vcm capacitor is not needed at 50 pF at 3.3 V in this simulation (not tested below 5 pF).

## dsm2-v33b: missing corners, seeds, supply, power (nominal capacitors, vcm 50 pF)
| group | row | strict / output (dB) | note |
|---|---|---|---|
| R tt/27 3.3 V | seed 2 / loose tolerance / trapezoidal | 83.7 / 88.1; 82.7 / 86.0; 85.6 / 85.4 | the missing nominal corner now exists in all three variants |
| R ff/-40 3.63 V | seed 2 / loose / trapezoidal | 84.3 / 88.1; 82.3 / 84.3; 82.4 / 81.4 | loose and trapezoidal are less trustworthy numerically; the seed-2 run is the cleanest; lowest 81.4 |
| S ss/-40 2.97 V | seed 1 / 2 / 3 | 85.6 / 90.1; 85.7 / 88.4; 86.1 / 89.2 | spread 1.7 dB |
| S tt/125 3.3 V | seed 1 / 2 / 3 | 83.9 / 88.0; 82.9 / 87.0; seed 3 stopped | spread 1.0 dB |
| V ss/-40 | 2.7 V | 81.0 / 87.7 | 317 uA |
| V ss/-40 | 2.5 V | 37.3 / 46.5 | 167 uA, HD3 -37 dBc: the 1.8 V cold signature (low current, HD3) |
| P OTA_SCALE 0.25 | ss/-40 2.97 V | 83.4 / 88.7 | 389 uA, 1.16 mW (0.5: 634 uA, 1.88 mW) |
| P OTA_SCALE 0.25 | ff/125 3.63 V | 80.1 / 86.6 | 1238 uA (0.5: 2014 uA); tt/125 stopped |
OTA stage noise (static, one stage): 7.7 uV (ss/-40) to 9.3 uV (ss/125) rms over 1 Hz to 2 kHz.

## Gate for wave 2 (from V33_PLAN.md)
- R: finished and explained (a solver stop is not a circuit result; the two corners that failed in dsm2-v33 now have results at 81.4 to 88.1 dB).
- S: scatter 1 to 2 dB across seeds (the plan allowed 3).
- V: the 74 dB line is crossed between 2.5 and 2.7 V at ss/-40. The loop works at 2.7 V with 3 dB less in-band SNDR than at 2.97 V. The rail must stay above about 2.7 V for this OTA; the shuttle rail tolerance is not documented (V33_PLAN.md).
- P: OTA_SCALE 0.25 holds the output above 86 dB at the two corners that finished.

## Warm-corner stops in dsm2-v33n and dsm2-v33m
dsm2-v33c (same small capacitors, no OTA noise injection, no mismatch) finished at tt/125, including set E, where dsm2-v33m stopped 6 of 6. So the stops come with the noise-injection wrapper or the mismatch parameters, not with the small capacitors. This does not say which of the two. The ss/-40 injection results stand (OTA noise costs at most 3.3 dB at four times the noise power).

## Next: dsm2-v33d (14 jobs)
Set E and OTA_SCALE 0.25 together, no noise injection: the 9-corner matrix (ss/tt/ff x -40/27/125 C) at 0.25 V, ss/-40 at 2.7 V with both OTA scales, and bin 7 and half-scale rows. The one real unknown is 2.7 V with OTA_SCALE 0.25. OTA noise is added as an allowance (about 3 dB), not simulated.
