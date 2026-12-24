# Output swing and headroom with the transistor-level latch (Actions `dsm2-swing`, 24 Dec, N = 8192, noiseless)

| case | Vref | input | SNDR 2 kHz | out1 amp V | out2 amp V | out1 min..max V |
|---|---|---|---|---|---|---|
| ss/125 Vref 0.5 | 0.5 | 0.25 | 76.1 | 0.583 | 0.454 | 0.12..1.29 |
| ss/125 ref | 0.4 | 0.2 | 80.0 | 0.480 | 0.381 | 0.24..1.20 |
| ss/125 a1 0.3 (Cs1 3 pF) | 0.4 | 0.2 | 79.8 | 0.389 | 0.330 | 0.33..1.10 |
| ss/125 input 0.1 | 0.4 | 0.1 | 81.0 | 0.375 | 0.316 | 0.33..1.08 |
| ss/125 Vref 0.3 | 0.3 | 0.15 | 82.9 | 0.359 | 0.287 | 0.35..1.07 |
| ss/125 Vref 0.25 | 0.25 | 0.125 | 83.2 | 0.296 | 0.239 | 0.42..1.02 |
| ss/125 input 0.3 | 0.4 | 0.3 | 72.8 | 0.476 | 0.349 | 0.23..1.19 |
| tt/27 ref | 0.4 | 0.2 | 85.0 | 0.491 | 0.372 | 0.17..1.15 |
| tt/27 Vref 0.3 | 0.3 | 0.15 | 84.5 | 0.371 | 0.288 | 0.30..1.04 |

* **At ss/125 the SNDR rises as the reference (and so the swing) falls: 76.1, 80.0, 82.9, 83.2 dB for Vref 0.5, 0.4, 0.3, 0.25 V.** At tt it hardly moves (85.0 to 84.5). Vref 0.3 V / input 0.15 V takes the corner spread from 5 dB to 1.6 dB (ss 82.9, tt 84.5).
* vcm sits at 0.72 V (ss) / 0.68 V (tt), so the outputs have about 0.7 V of room downwards and 1.1 V upwards. The out1 minimum is 0.12 to 0.24 V in the worse cases, close to the low rail (footer nfet in series with the output nfet). Within the Vref sweep the SNDR follows the out1 minimum, but the vcm test below shows that this is a coincidence of the amplitude: raising vcm (out1 minimum 0.24 to 0.36 V) did not change the SNDR.
* The a1 = 0.3 case lowers out1 amplitude by 19 % but not the SNDR (79.8), so out1 amplitude alone is not the lever; the reference level (and with it out2) is.
* **Input 0.3 V (0.75 Vref) loses 7 dB (72.8)** with almost the same out1 swing: near overload. Keep the input at 0.5 Vref or less.
* **Cost of Vref 0.3 V:** the signal power falls 2.5 dB, so the kT/C and OTA-noise limited SNR falls by the same 2.5 dB. Noise is not in this simulation; check against the noise budget before fixing Vref.
* **vcm test (`dsm2-vcm`, ss/125, real latch, Vref 0.4):** vcm 0.718 / 0.741 / 0.756 / 0.779 / 0.799 V gave 80.0 / 80.0 / 79.7 / 79.8 / 79.9 dB with the out1 minimum rising 0.24 to 0.36 V. **Low-side headroom is therefore not the limit; raising vcm does not help.** At 40/14 um: tt/27 83.1 dB (base 85.0), ff/-40 86.0 dB (base 83.1): mixed. Supply current is 25 to 30 % higher. Not adopted.
* What moves the SNDR is the output amplitude in volts. A likely reason is the OTA gain falling away from vcm (98 at the centre, 54 at -0.4 V at ss/125), not tested directly. Vref 0.3 V remains the lever.
