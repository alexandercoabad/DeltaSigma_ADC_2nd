### tone bin 7, input 0.15 V, kT/C + 100 uV reference noise, seed 1. References at tt/125: control real -74.1 dBc / 73.7 dB; ideal OTA gain 117 -85.9 / 81.1; real L1_W80 -77.5 / 77.0

| run | corner / T / Vdd | strict SNDR (dB) | ENOB | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | out1 / out2 swing (x Vref) | mean Idd (uA) | attempts |
|---|---|---|---|---|---|---|---|---|
| real_ss125 | ss / 125.0 / 1.62 | 78.5 | 12.75 | -79.4 | 85.8 | 1.29 / 0.96 | 110 | [(8322.0, True)] |
| real_ssm40 | ss / -40.0 / 1.62 | nan | nan | nan | nan | 0.08 / 0.02 | 0 | [(8322.0, True)] |
| real_tt27 | tt / 27.0 / 1.8 | 82.2 | 13.37 | -86.4 | 84.3 | 1.23 / 0.89 | 149 | [(8322.0, True)] |
| real_ttm40 | tt / -40.0 / 1.8 | 79.0 | 12.83 | -80.0 | 86.0 | 1.34 / 0.96 | 47 | [(8322.0, True)] |
| tbl_c | tt / 125.0 / 1.8 | 74.3 | 12.05 | -74.6 | 85.6 | 1.10 / 0.84 | 69 | [(8322.0, True)] |
| tbl_l1 | tt / 125.0 / 1.8 | 76.5 | 12.42 | -77.5 | 83.4 | 1.12 / 0.85 | 37 | [(8322.0, True)] |

tbl_c / tbl_l1: HD2 still near the real value = the static curve causes it; near -85 dBc = dynamic cause.
