### Why the L1_W80 loop is dead at ss/-40, 1.62 V: tone bin 3, N = 4096

| run | vcm (V) | out1 min / max (V) | verdict | strict SNDR (dB) | mean Idd (uA) | out1 / out2 low-rail fraction | longest same-bit run | attempts |
|---|---|---|---|---|---|---|---|---|
| L05_v162 | 0.576 | -0.01 / 0.05 | DEAD | nan | 1 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_tt40_v162 | 0.550 | -0.00 / 0.04 | DEAD | nan | 1 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_v162_amp0p05 | 0.549 | -0.00 / 0.03 | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_v162_amp0p10 | 0.549 | -0.01 / 0.04 | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_v162_ci1_17 | 0.549 | -0.01 / 0.04 | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_v162_ci1_27 | 0.549 | -0.01 / 0.04 | DEAD | nan | 0 | 1.00 / 1.00 | 4096 | [(4226.0, True)] |
| L10_v180 | 0.629 | -0.26 / 1.39 | alive | 32.3 | 19 | 0.29 / 0.59 | 25 | [(4226.0, True)] |

Read with the header of the workflow: which variant comes alive tells the cause.
