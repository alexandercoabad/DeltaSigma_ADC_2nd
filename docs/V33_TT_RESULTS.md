# 3.3 V loop: the tt corners, dsm2-v33e (28 Dec 2026)

Caps set E (Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF), vcm 10 pF, OTA_SCALE 0.25, 3.3 V, bin 5, 0.25 V per side unless stated. Output = python CIC3 model. Target 74 dB. No OTA noise, no mismatch.

| corner | variant | strict (dB) | output (dB) | HD3 (dBc) | out2 swing (Vref) |
|---|---|---|---|---|---|
| tt/27 | seed 2, default tolerances | 81.7 | **87.3** | -82.4 | 0.95 |
| tt/27 | loose tolerances | 80.3 | 78.9 | -83.8 | 0.94 |
| tt/27 | trapezoidal | 82.6 | 78.9 | -87.4 | 2.17 |
| tt/125 | seed 2, default tolerances | 78.2 | **84.8** | -79.1 | 0.91 |
| tt/125 | loose tolerances | 78.4 | 80.9 | -80.0 | 1.00 |
| tt/125 | trapezoidal | 74.4 | 72.6 | -82.5 | 2.48 |
| tt/125, 0.15 V | trapezoidal | 76.2 | 73.1 | -88.6 | 1.14 |
| tt/125, 0.15 V | seed 2 | solver stop | | | |

## Reading
- Both corners now have a result at the default tolerances (the setting used for every cold and fast corner): 87.3 dB (tt/27) and 84.8 dB (tt/125). With dsm2-v33d that gives a result at all nine corners of ss/tt/ff x -40/27/125 C for this capacitor set; tt/27 and tt/125 are the two least certain.
- The numerical settings move the result by 6 to 12 dB at the same corner and noise draw: tt/27 87.3 (default) against 78.9 (loose and trapezoidal); tt/125 84.8 against 80.9 and 72.6. That is more than the 1 to 3 dB seed spread at the cold corners. The trapezoidal runs have an integrator 2 swing of 2.2 to 2.5 Vref (default runs: 0.9 to 1.0; all other 3.3 V runs of this study: 0.7 to 1.05), which is not physical for this loop, so I treat the trapezoidal results as numerical artefacts. I cannot show that for the loose runs, whose swing is normal (0.94 to 1.00).
- The in-band strict SNDR at tt/125 (74.4 to 78.4 dB) is the lowest of all corners; the warm corners as a group are weakest (ss/125 80.0, ff/125 78.8). The default-tolerance value, 78.2, is consistent with that trend.
- Two of the seven variants (tt/125 trapezoidal, 72.6 dB, and its half-scale twin, 73.1 dB) are below 74 dB at the output. Their swing is the reason I do not use them, not a proof that they are wrong.

## What can be claimed
The warm tt result is supported by single default-tolerance runs (87.3 and 84.8 dB) that two variant settings do not confirm (78.9 to 80.9 dB with loose tolerances). A claim for the full nine-corner matrix should say that tt/27 and tt/125 are "single run, sensitive to solver settings (78.9 to 87.3 dB)". The seven other corners are clean (84.4 to 89.5 dB output).

## Next: dsm2-v33f (8 jobs)
Default tolerances, tt/27 and tt/125: seeds 3 and 4, and half the time step (dtdiv 400) with seeds 1 and 2. If the default-tolerance runs agree within about 3 dB and the half-step runs agree with them, the loose and trapezoidal values are artefacts. If the half-step runs come out lower (78 to 81 dB), the warm tt corners are genuinely weaker; they would still clear 74 dB at the output.
