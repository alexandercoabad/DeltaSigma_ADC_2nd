| run | strict SNDR (dB) | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | Idd (uA) | diff out2 swing (Vref) |
|---|---|---|---|---|---|---|
| spur_m11 | 85.6 | -95.7 | 86.0 | -102.2 | 11 | 0.81 |
| spur_ss0 | 87.5 | -101.3 | 87.6 | -98.1 | 28 | 0.85 |
| spur_ssm20 | 84.4 | -92.6 | 85.1 | -98.5 | 17 | 0.80 |
| spur_ssm40_a25 | 89.9 | -93.9 | 92.0 | -114.7 | 10 | 0.93 |
| spur_tt125_a27 | 89.1 | -95.7 | 90.2 | -99.4 | 807 | 1.18 |
| spur_vdd18 | 86.0 | -88.8 | 89.2 | -99.1 | 69 | 1.16 |
| spur_zero | 50.9 | -63.9 | 51.1 | -65.2 | 12 | 0.73 |
| file | in-band strict SNDR (dB) | output SNDR 16-bit, median of 16 phases (dB) | spread min / max (dB) | output SNDR unrounded (dB) | tone amplitude (fraction of half range, after CIC droop) |
|---|---|---|---|---|---|
| spur_m11 | 85.6 | 82.7 | 81.7 / 83.6 | 84.0 | 0.28 |
| spur_ss0 | 87.5 | 83.5 | 82.2 / 84.8 | 84.2 | 0.39 |
| spur_ssm20 | 84.4 | 81.1 | 80.6 / 82.0 | 81.6 | 0.40 |
| spur_ssm40_a25 | 89.9 | 64.7 | 64.4 / 64.8 | 64.6 | 0.67 |
| spur_tt125_a27 | 89.1 | 86.4 | 85.6 / 87.7 | 87.4 | 0.70 |
| spur_vdd18 | 86.0 | 85.3 | 84.0 / 87.3 | 86.5 | 0.39 |
| spur_zero | 50.9 | 50.7 | 49.5 / 53.2 | 52.0 | 0.01 |

### Largest bin between the band edge and 4 kHz

| run | in-band strict SNDR (dB) | bin (Hz) | dBc re measured tone | dB re ideal half-scale tone | 2-4 kHz noise re ideal half-scale tone (dB) | 0-2 kHz noise re ideal half-scale tone (dB) |
|---|---|---|---|---|---|---|
| spur_m11 | 85.6 | 3250 | -87.1 | -86.8 | -82.4 | -85.3 |
| spur_ss0 | 87.5 | 2625 | -70.9 | -70.8 | -68.9 | -87.4 |
| spur_ssm20 | 84.4 | 2625 | -65.4 | -65.3 | -63.6 | -84.3 |
| spur_ssm40_a25 | 89.9 | 2625 | -46.3 | -41.7 | -40.0 | -85.3 |
| spur_tt125_a27 | 89.1 | 2625 | -79.5 | -74.5 | -72.4 | -84.1 |
| spur_vdd18 | 86.0 | 3250 | -85.5 | -85.6 | -77.9 | -86.0 |
| spur_zero | 50.9 | 3625 | -54.5 | -88.2 | -81.4 | -84.6 |
