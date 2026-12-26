> **Superseded 26 Dec.** The SNDR column uses the plain-mean definition; bin 1 was an analysis artefact (docs/BIN1_FINDING.md), not an OTA effect. Do not quote these SNDR values; re-evaluate with sim/resndr.py or sim/reeval_all.py.

### As the harness computes it
| run | corner | T (C) | SNDR (dB) | ENOB | HD2 (dBc) | HD3 (dBc) | in-band floor excl. harmonics (dBc) | mismatches | out1 / out2 swing (Vref) | fclk (MHz) | mean analog supply current (uA) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| w100 | tt | 27 | 85.4 | 13.89 | -80.6 | -93.3 | -85.3 | 0 | 1.06 / 0.77 | 1.024 | 336 |
| w120_ss40 | ss | -40 | 70.2 | 11.37 | -94.5 | -81.9 | -70.2 | 0 | 1.22 / 0.90 | 1.024 | 74 |
| w120_ss125 | ss | 125 | 80.8 | 13.13 | -77.7 | -91.1 | -80.8 | 0 | 1.02 / 0.76 | 1.024 | 656 |
| w120 | tt | 27 | 72.4 | 11.74 | -81.7 | -87.7 | -72.4 | 0 | 1.05 / 0.76 | 1.024 | 387 |
| w160_ff40 | ff | -40 | 75.5 | 12.25 | -87.0 | -91.7 | -75.5 | 0 | 1.08 / 0.78 | 1.024 | 248 |
| w160_ss40 | ss | -40 | 72.5 | 11.75 | -88.4 | -80.4 | -72.5 | 0 | 1.16 / 0.87 | 1.024 | 96 |
| w160_ss125 | ss | 125 | 81.8 | 13.30 | -77.1 | -85.6 | -81.8 | 0 | 1.01 / 0.74 | 1.024 | 783 |
| w160_ss125_noise | ss | 125 | 82.4 | 13.40 | -79.2 | -84.9 | -82.4 | 0 | 1.01 / 0.74 | 1.024 | 783 |
| w160_tt40 | tt | -40 | 80.8 | 13.14 | -87.8 | -85.6 | -80.8 | 0 | 1.12 / 0.82 | 1.024 | 160 |
| w160_b5 | tt | 27 | 81.4 | 13.23 | -81.9 | -94.1 | -95.1 | 0 | 1.02 / 0.74 | 1.024 | 476 |
| w160_b7 | tt | 27 | 81.4 | 13.24 | -81.6 | -94.4 | -94.9 | 0 | 1.04 / 0.75 | 1.024 | 476 |
| w160_noise | tt | 27 | 91.5 | 14.91 | -81.7 | -85.3 | -90.0 | 0 | 1.03 / 0.75 | 1.024 | 476 |
| w160_tt125 | tt | 125 | 75.7 | 12.28 | -75.8 | -87.0 | -75.7 | 0 | 1.02 / 0.72 | 1.024 | 971 |

Settings differ per run name (see the workflow header); N is as given in the run, StrongARM latch unless the run says otherwise. Supply current = mean over the run of the Vdda source (OTAs, vcm replica, latch; the ideal clock pulses are not on it); empty where the run did not record it. Process and temperature are varied separately: if the gap follows the temperature column, it is temperature (OTA gain, leakage, switch resistance); if it follows the process column, it is the slow devices.

### Strict SNDR and bins 1, 2 in dBc
| run | N | tone bin | SNDR harness (dB) | SNDR strict (dB) | bin 1 (dBc) | bin 2 (dBc) |
|---|---|---|---|---|---|---|
| ota-w100/w100 | 8192 | 9 | 85.4 | 85.3 | -85.6 | -124.0 |
| ota-w120/w120 | 8192 | 9 | 72.4 | 72.4 | -72.4 | -118.8 |
| ota-w120_ss125/w120_ss125 | 8192 | 9 | 80.8 | 80.8 | -80.9 | -114.2 |
| ota-w120_ss40/w120_ss40 | 8192 | 9 | 70.2 | 70.2 | -70.2 | -113.7 |
| ota-w160_b5/w160_b5 | 8192 | 5 | 81.4 | 81.4 | -98.9 | -118.4 |
| ota-w160_b7/w160_b7 | 8192 | 7 | 81.4 | 81.4 | -100.0 | -119.2 |
| ota-w160_ff40/w160_ff40 | 8192 | 9 | 75.5 | 75.5 | -75.5 | -118.2 |
| ota-w160_noise/w160_noise | 8192 | 9 | 91.5 | 90.0 | -104.4 | -104.3 |
| ota-w160_ss125/w160_ss125 | 8192 | 9 | 81.8 | 81.8 | -81.9 | -116.9 |
| ota-w160_ss125_noise/w160_ss125_noise | 8192 | 9 | 82.4 | 82.4 | -83.0 | -101.7 |
| ota-w160_ss40/w160_ss40 | 8192 | 9 | 72.5 | 72.5 | -72.5 | -115.4 |
| ota-w160_tt125/w160_tt125 | 8192 | 9 | 75.7 | 75.7 | -75.7 | -112.5 |
| ota-w160_tt40/w160_tt40 | 8192 | 9 | 80.8 | 80.8 | -80.9 | -119.4 |

### Low bins, absolute (dB re full-scale sine) and bit-stream segment means
| run | bin1 | bin2 | bin3 | bin4 | segment means x1e3 (8 segments) |
|---|---|---|---|---|---|
| ota-w100/w100 | -89.9 | -128.3 | -129.4 | -125.2 | 46.9 43.0 11.7 -29.3 -54.7 -52.7 -21.5 19.5 |
| ota-w120/w120 | -76.8 | -123.2 | -123.5 | -118.4 | 50.8 46.9 15.6 -25.4 -52.7 -48.8 -17.6 23.4 |
| ota-w120_ss125/w120_ss125 | -85.3 | -118.6 | -123.2 | -122.9 | 46.9 44.9 11.7 -27.3 -54.7 -50.8 -19.5 19.5 |
| ota-w120_ss40/w120_ss40 | -74.5 | -118.0 | -118.4 | -119.3 | 50.8 48.8 17.6 -23.4 -50.8 -46.9 -17.6 25.4 |
| ota-w160_b5/w160_b5 | -103.3 | -122.7 | -122.3 | -12.1 | 144.5 13.7 -183.6 226.6 -156.2 -25.4 171.9 -236.3 |
| ota-w160_b7/w160_b7 | -104.3 | -123.6 | -126.0 | -135.8 | -23.4 27.3 60.5 56.6 11.7 -39.1 -72.3 -66.4 |
| ota-w160_ff40/w160_ff40 | -79.8 | -122.5 | -123.1 | -124.4 | 48.8 46.9 13.7 -25.4 -52.7 -50.8 -17.6 21.5 |
| ota-w160_noise/w160_noise | -108.8 | -108.6 | -106.5 | -112.0 | 44.9 43.0 11.7 -29.3 -58.6 -52.7 -23.4 19.5 |
| ota-w160_ss125/w160_ss125 | -86.2 | -121.3 | -120.8 | -124.3 | 39.1 37.1 3.9 -35.2 -62.5 -58.6 -27.3 13.7 |
| ota-w160_ss125_noise/w160_ss125_noise | -87.4 | -106.1 | -103.4 | -110.4 | 39.1 37.1 3.9 -35.2 -62.5 -58.6 -27.3 13.7 |
| ota-w160_ss40/w160_ss40 | -76.8 | -119.7 | -117.8 | -123.3 | 48.8 44.9 13.7 -25.4 -54.7 -50.8 -17.6 21.5 |
| ota-w160_tt125/w160_tt125 | -80.1 | -116.9 | -114.5 | -114.6 | 41.0 37.1 5.9 -35.2 -60.5 -56.6 -27.3 13.7 |
| ota-w160_tt40/w160_tt40 | -85.2 | -123.7 | -121.3 | -122.6 | 48.8 46.9 13.7 -27.3 -52.7 -50.8 -19.5 21.5 |
