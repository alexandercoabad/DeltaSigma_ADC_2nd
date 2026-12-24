| case | HD2 dBc | HD3 dBc | HD5 dBc | THD(2..5) dBc | N+D to bin 64 dB | floor 8-16 | floor 16-32 | floor 64-128 (dBc/bin) | out1/out2 swing (Vref) | vcm V | latch: bit != feedback / mid-level |
|---|---|---|---|---|---|---|---|---|---|---|---|
| latch-ff_m40 | -82.2 | -90.0 | -88.6 | -80.2 | 63.6 | -73.0 | -61.1 | -41.7 | 1.31 / 0.97 | 0.667 | 0 / 0 |
| latch-ss_125 | -73.3 | -87.5 | -98.8 | -73.1 | 65.0 | -75.1 | -61.4 | -40.1 | 1.20 / 0.95 | 0.718 | 0 / 0 |
| latch-ss_125_m20mV | -72.7 | -86.1 | -92.8 | -72.5 | 63.1 | -73.1 | -61.3 | -40.5 | 1.19 / 0.95 | 0.718 | 0 / 0 |
| latch-ss_125_p20mV | -73.2 | -86.2 | -91.7 | -72.9 | 66.7 | -76.2 | -61.9 | -40.7 | 1.21 / 0.96 | 0.718 | 0 / 0 |
| latch-ss_125_p50mV | -73.5 | -88.1 | -96.1 | -73.3 | 64.0 | -73.7 | -64.4 | -40.7 | 1.19 / 0.94 | 0.718 | 0 / 0 |
| latch-tt_27 | -80.1 | -89.4 | -95.0 | -79.4 | 65.8 | -75.3 | -64.2 | -41.5 | 1.23 / 0.93 | 0.684 | 0 / 0 |

Reference, N = 8192 expressed in N = 2048 bins: tt/27 floor -77.3 / -66.3 / -42.4, ff/-40 -73.3 / -66.8 / -42.4, ss/125 (the 50.5 dB run) -54.5 / -53.9 / -41.5. HD values at N = 2048 are single-bin: when the floor is white they just read the floor. Single-bin values at N = 2048 vary by +-5 dB or more.

| case | SNDR 2 kHz dB | ENOB | bit != feedback | mid-level | out1/out2 swing (Vref) |
|---|---|---|---|---|---|
| latch-ff_m40 | 83.1 | 13.51 | 0 | 0 | 1.31 / 0.97 |
| latch-ss_125 | 80.0 | 13.00 | 0 | 0 | 1.20 / 0.95 |
| latch-ss_125_m20mV | 78.7 | 12.77 | 0 | 0 | 1.19 / 0.95 |
| latch-ss_125_p20mV | 79.7 | 12.95 | 0 | 0 | 1.21 / 0.96 |
| latch-ss_125_p50mV | 80.0 | 12.99 | 0 | 0 | 1.19 / 0.94 |
| latch-tt_27 | 85.0 | 13.82 | 0 | 0 | 1.23 / 0.93 |
