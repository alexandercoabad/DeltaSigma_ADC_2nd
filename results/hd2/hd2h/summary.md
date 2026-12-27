### tt/125, tone bin 7, kT/C + 100 uV reference noise, seed 1, OTA L 1.0 W 80. References at 0.15 V, ci1 10 pF: real L1_W80 -77.5 dBc / 77.0 dB, out1 swing 1.2 x Vref; ideal OTA -85.9 / 81.1

| run (settings) | corner / T / Vdd | strict SNDR (dB) | ENOB | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | out1 / out2 swing (x Vref) | mean Idd (uA) | attempts |
|---|---|---|---|---|---|---|---|---|
| ci1_17_a20 | tt / 125.0 / 1.8 | 73.5 | 11.92 | -73.6 | 89.4 | 0.98 / 0.78 | 338 | [(8322.0, True)] |
| ci1_17_a25 | tt / 125.0 / 1.8 | 70.9 | 11.49 | -71.0 | 88.5 | 1.10 / 0.83 | 338 | [(8322.0, True)] |
| ci1_17_ci2_6 | tt / 125.0 / 1.8 | 77.2 | 12.54 | -77.8 | 86.0 | 0.88 / 0.59 | 338 | [(8322.0, True)] |
| ci1_22 | tt / 125.0 / 1.8 | 79.8 | 12.96 | -80.6 | 87.5 | 0.81 / 0.78 | 338 | [(8322.0, True)] |
| ci1_27 | tt / 125.0 / 1.8 | 74.9 | 12.14 | -75.5 | 83.7 | 0.77 / 0.78 | 338 | [(8322.0, True)] |
| ci1_27_a25 | tt / 125.0 / 1.8 | 71.4 | 11.57 | -71.5 | 86.7 | 1.01 / 0.82 | 338 | [(8322.0, True)] |

Compare with the hd2g table in the header: HD2 against the out1 swing, SNDR without HD2 against the loop gain, and the full-scale rows against 73.9 dB (0.20 V) and 71.2 dB (0.25 V) at ci1 10 pF.
