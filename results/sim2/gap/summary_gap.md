| run | corner | T (C) | SNDR (dB) | ENOB | HD2 (dBc) | HD3 (dBc) | in-band floor excl. harmonics (dBc) | mismatches | out1 / out2 swing (Vref) |
|---|---|---|---|---|---|---|---|---|---|
| ss_-40 | ss | -40 | 36.2 | 5.71 | -37.4 | -39.3 | -44.3 | 0 | 1.50 / 1.42 |
| ss_27 | ss | 27 | 81.4 | 13.22 | -74.7 | -88.4 | -73.3 | 0 | 1.25 / 0.94 |
| ss_125 | ss | 125 | 80.0 | 13.00 | -73.3 | -87.5 | -86.9 | 0 | 1.20 / 0.95 |
| tt_-40 | tt | -40 | 57.1 | 9.19 | -51.5 | -67.0 | -77.4 | 0 | 1.28 / 0.93 |
| tt_27 | tt | 27 | 85.0 | 13.82 | -80.1 | -89.4 | -76.1 | 0 | 1.23 / 0.93 |
| tt_125 | tt | 125 | 77.9 | 12.64 | -71.3 | -85.1 | -72.0 | 0 | 1.16 / 0.91 |

Same loop in every row except the run name (N = 8192, tone 375 Hz, 4x switches, 50 pF on vcm, StrongARM latch, noiseless). Process and temperature are varied separately: if the gap follows the temperature column, it is temperature (OTA gain, leakage, switch resistance); if it follows the process column, it is the slow devices.

```
{'corner': 'ss', 'temp': -40.0, 'vcm': 0.663, 'dv_at_out_eq_vcm_mV': -7.0, 'gain_at_out_eq_vcm': 137.601, 'gain_peak': 142.075, 'Iq_uA': 7.153}
{'corner': 'ss', 'temp': 125.0, 'vcm': 0.718, 'dv_at_out_eq_vcm_mV': -8.5, 'gain_at_out_eq_vcm': 97.675, 'gain_peak': 100.463, 'Iq_uA': 85.897}
{'corner': 'ss', 'temp': 27.0, 'vcm': 0.684, 'dv_at_out_eq_vcm_mV': -7.0, 'gain_at_out_eq_vcm': 125.541, 'gain_peak': 130.552, 'Iq_uA': 30.575}
{'corner': 'tt', 'temp': -40.0, 'vcm': 0.664, 'dv_at_out_eq_vcm_mV': -8.0, 'gain_at_out_eq_vcm': 127.219, 'gain_peak': 133.187, 'Iq_uA': 12.749}
{'corner': 'tt', 'temp': 125.0, 'vcm': 0.718, 'dv_at_out_eq_vcm_mV': -12.0, 'gain_at_out_eq_vcm': 88.901, 'gain_peak': 92.383, 'Iq_uA': 112.242}
{'corner': 'tt', 'temp': 27.0, 'vcm': 0.684, 'dv_at_out_eq_vcm_mV': -9.5, 'gain_at_out_eq_vcm': 115.681, 'gain_peak': 120.577, 'Iq_uA': 45.202}
```
