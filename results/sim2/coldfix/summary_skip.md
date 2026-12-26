> **Superseded 26 Dec.** The SNDR column uses the plain-mean definition at tone bin 9; the start-up skip had no effect because the bin-1 spur was an analysis artefact (docs/BIN1_FINDING.md). Do not quote these SNDR values.

### As the harness computes it (tone window M-3..M+3 is signal)
| run | corner | T (C) | SNDR (dB) | ENOB | HD2 (dBc) | HD3 (dBc) | in-band floor excl. harmonics (dBc) | mismatches | out1 / out2 swing (Vref) | fclk (MHz) | mean analog supply current (uA) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| b3_s2048 | tt | 27 | 87.2 | 14.19 | -81.5 | -94.5 | -71.9 | 0 | 1.08 / 0.78 | 1.024 | 283 |
| b5_s2048 | tt | 27 | 75.1 | 12.19 | -81.0 | -89.7 | -76.6 | 0 | 1.11 / 0.81 | 1.024 | 283 |
| long_s128 | tt | 27 | 85.0 | 13.83 | -81.9 | -85.7 | -85.0 | 0 | 1.13 / 0.82 | 1.024 | 283 |
| s1024 | tt | 27 | 76.7 | 12.45 | -80.4 | -83.3 | -76.7 | 0 | 1.12 / 0.82 | 1.024 | 283 |
| s128 | tt | 27 | 71.9 | 11.64 | -80.3 | -83.9 | -71.8 | 0 | 1.12 / 0.82 | 1.024 | 283 |
| s2048 | tt | 27 | 71.8 | 11.63 | -81.3 | -83.4 | -71.8 | 0 | 1.13 / 0.82 | 1.024 | 283 |
| s4096 | tt | 27 | 76.5 | 12.42 | -82.3 | -84.6 | -76.5 | 0 | 1.13 / 0.82 | 1.024 | 283 |
| ss_m40_s2048 | ss | -40 | 75.6 | 12.27 | -82.5 | -78.2 | -75.6 | 0 | 1.27 / 0.93 | 1.024 | 51 |
| tt125_s2048 | tt | 125 | 87.4 | 14.22 | -75.2 | -86.7 | -87.2 | 0 | 1.05 / 0.77 | 1.024 | 628 |

Settings differ per run name (see the workflow header); N is as given in the run, StrongARM latch unless the run says otherwise. Supply current = mean over the run of the Vdda source (OTAs, vcm replica, latch; the ideal clock pulses are not on it); empty where the run did not record it. Process and temperature are varied separately: if the gap follows the temperature column, it is temperature (OTA gain, leakage, switch resistance); if it follows the process column, it is the slow devices.

### Strict SNDR (only the tone's three bins are signal) and bins 1, 2 in dBc
| run | N | tone bin | SNDR harness (dB) | SNDR strict (dB) | bin 1 (dBc) | bin 2 (dBc) |
|---|---|---|---|---|---|---|
| skip-b3_s2048/b3_s2048 | 8192 | 3 | 87.2 | 71.4 | -71.9 | - |
| skip-b5_s2048/b5_s2048 | 8192 | 5 | 75.1 | 75.1 | -76.6 | -125.1 |
| skip-long_s128/long_s128 | 16384 | 18 | 85.0 | 85.0 | -85.3 | -115.3 |
| skip-s1024/s1024 | 8192 | 9 | 76.7 | 76.7 | -76.7 | -112.4 |
| skip-s128/s128 | 8192 | 9 | 71.9 | 71.8 | -71.9 | -114.3 |
| skip-s2048/s2048 | 8192 | 9 | 71.8 | 71.8 | -71.8 | -111.7 |
| skip-s4096/s4096 | 8192 | 9 | 76.5 | 76.5 | -76.6 | -115.2 |
| skip-ss_m40_s2048/ss_m40_s2048 | 8192 | 9 | 75.6 | 75.6 | -75.9 | -112.9 |
| skip-tt125_s2048/tt125_s2048 | 8192 | 9 | 87.4 | 87.2 | -87.6 | -112.5 |
