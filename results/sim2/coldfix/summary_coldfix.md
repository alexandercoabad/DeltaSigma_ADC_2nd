| run | corner | T (C) | SNDR (dB) | ENOB | HD2 (dBc) | HD3 (dBc) | in-band floor excl. harmonics (dBc) | mismatches | out1 / out2 swing (Vref) |
|---|---|---|---|---|---|---|---|---|---|
| A_ff_-40 | ff | -40 | 85.8 | 13.95 | -82.3 | -88.6 | -85.4 | 0 | 1.19 / 0.86 |
| A_ss_-40 | ss | -40 | 60.0 | 9.67 | -55.2 | -64.0 | -80.8 | 0 | 1.24 / 0.92 |
| A_ss_125 | ss | 125 | 79.3 | 12.89 | -73.2 | -84.7 | -86.5 | 0 | 1.07 / 0.80 |
| A_tt_-40 | tt | -40 | 86.2 | 14.03 | -88.4 | -86.8 | -82.3 | 0 | 1.21 / 0.89 |
| A_tt_27 | tt | 27 | 83.8 | 13.63 | -78.0 | -88.7 | -100.5 | 0 | 1.09 / 0.79 |
| A_tt_125 | tt | 125 | 77.6 | 12.60 | -71.3 | -83.2 | -82.1 | 0 | 1.05 / 0.75 |
| B_ff_-40 | ff | -40 | 85.5 | 13.91 | -79.9 | -90.4 | -78.6 | 0 | 1.09 / 0.81 |
| B_ss_-40 | ss | -40 | 49.3 | 7.90 | -44.8 | -52.8 | -87.5 | 0 | 1.10 / 0.84 |
| B_ss_125 | ss | 125 | 79.2 | 12.86 | -73.0 | -84.6 | -81.7 | 0 | 1.07 / 0.83 |
| B_tt_-40 | tt | -40 | 87.4 | 14.22 | -87.7 | -88.2 | -78.7 | 0 | 1.15 / 0.87 |
| B_tt_27 | tt | 27 | 10.9 | 1.51 | -9.8 | -14.8 | -4.1 | 0 | 1.03 / 0.79 |
| B_tt_125 | tt | 125 | 77.5 | 12.59 | -71.3 | -83.5 | -70.3 | 0 | 1.00 / 0.77 |
| C_ff_-40 | ff | -40 | 87.2 | 14.19 | -85.1 | -89.3 | -83.1 | 0 | 1.31 / 0.96 |
| C_ss_-40 | ss | -40 | 35.5 | 5.60 | -32.6 | -37.3 | -58.7 | 0 | 1.68 / 1.50 |
| C_ss_125 | ss | 125 | 79.1 | 12.85 | -72.6 | -85.5 | -78.5 | 0 | 1.19 / 0.86 |
| C_tt_-40 | tt | -40 | 86.2 | 14.02 | -82.9 | -88.2 | -100.6 | 0 | 1.33 / 0.97 |
| C_tt_27 | tt | 27 | 83.4 | 13.56 | -77.9 | -87.5 | -79.7 | 0 | 1.21 / 0.87 |
| C_tt_125 | tt | 125 | 77.2 | 12.54 | -70.7 | -84.0 | -72.2 | 0 | 1.17 / 0.83 |
| D_ff_-40 | ff | -40 | 88.4 | 14.39 | -85.4 | -92.2 | -78.3 | 0 | 1.19 / 0.85 |
| D_ss_-40 | ss | -40 | 83.6 | 13.60 | -82.8 | -85.9 | -75.4 | 0 | 1.28 / 0.95 |
| D_ss_125 | ss | 125 | 83.4 | 13.57 | -76.8 | -90.8 | -87.9 | 0 | 1.06 / 0.79 |
| D_tt_-40 | tt | -40 | 91.4 | 14.89 | -92.1 | -94.5 | -75.3 | 0 | 1.25 / 0.92 |
| D_tt_27 | tt | 27 | 86.9 | 14.14 | -81.6 | -93.9 | -71.8 | 0 | 1.08 / 0.78 |
| D_tt_125 | tt | 125 | 81.8 | 13.30 | -74.9 | -91.6 | -87.1 | 0 | 1.04 / 0.75 |

Same loop in every row except the run name (N = 8192, tone 375 Hz, 4x switches, 50 pF on vcm, StrongARM latch, noiseless). Process and temperature are varied separately: if the gap follows the temperature column, it is temperature (OTA gain, leakage, switch resistance); if it follows the process column, it is the slow devices.

OTA supply current (uA) and gain at each corner:
```
{'corner': 'ff', 'temp': -40.0, 'vcm': 0.654, 'dv_at_out_eq_vcm_mV': -2.0, 'gain_at_out_eq_vcm': 118.068, 'gain_peak': 123.006, 'Iq_uA': 76.471}
{'corner': 'ss', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -3.0, 'gain_at_out_eq_vcm': 132.367, 'gain_peak': 138.68, 'Iq_uA': 28.002}
{'corner': 'ss', 'temp': 125.0, 'vcm': 0.717, 'dv_at_out_eq_vcm_mV': -7.5, 'gain_at_out_eq_vcm': 98.97, 'gain_peak': 101.7, 'Iq_uA': 276.414}
{'corner': 'tt', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -2.5, 'gain_at_out_eq_vcm': 125.026, 'gain_peak': 130.744, 'Iq_uA': 48.012}
{'corner': 'tt', 'temp': 125.0, 'vcm': 0.715, 'dv_at_out_eq_vcm_mV': -7.0, 'gain_at_out_eq_vcm': 92.183, 'gain_peak': 94.561, 'Iq_uA': 348.331}
{'corner': 'tt', 'temp': 27.0, 'vcm': 0.676, 'dv_at_out_eq_vcm_mV': -4.5, 'gain_at_out_eq_vcm': 115.305, 'gain_peak': 119.607, 'Iq_uA': 156.567}
{'corner': 'ff', 'temp': -40.0, 'vcm': 0.654, 'dv_at_out_eq_vcm_mV': -2.0, 'gain_at_out_eq_vcm': 118.068, 'gain_peak': 123.006, 'Iq_uA': 76.471}
{'corner': 'ss', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -3.0, 'gain_at_out_eq_vcm': 132.367, 'gain_peak': 138.68, 'Iq_uA': 28.002}
{'corner': 'ss', 'temp': 125.0, 'vcm': 0.717, 'dv_at_out_eq_vcm_mV': -7.5, 'gain_at_out_eq_vcm': 98.97, 'gain_peak': 101.7, 'Iq_uA': 276.414}
{'corner': 'tt', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -2.5, 'gain_at_out_eq_vcm': 125.026, 'gain_peak': 130.744, 'Iq_uA': 48.012}
{'corner': 'tt', 'temp': 125.0, 'vcm': 0.715, 'dv_at_out_eq_vcm_mV': -7.0, 'gain_at_out_eq_vcm': 92.183, 'gain_peak': 94.561, 'Iq_uA': 348.331}
{'corner': 'tt', 'temp': 27.0, 'vcm': 0.676, 'dv_at_out_eq_vcm_mV': -4.5, 'gain_at_out_eq_vcm': 115.305, 'gain_peak': 119.607, 'Iq_uA': 156.567}
{'corner': 'ff', 'temp': -40.0, 'vcm': 0.654, 'dv_at_out_eq_vcm_mV': -1.5, 'gain_at_out_eq_vcm': 118.385, 'gain_peak': 122.926, 'Iq_uA': 40.641}
{'corner': 'ss', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -2.0, 'gain_at_out_eq_vcm': 133.172, 'gain_peak': 139.43, 'Iq_uA': 14.373}
{'corner': 'ss', 'temp': 125.0, 'vcm': 0.713, 'dv_at_out_eq_vcm_mV': -5.0, 'gain_at_out_eq_vcm': 96.044, 'gain_peak': 99.924, 'Iq_uA': 161.043}
{'corner': 'tt', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -2.0, 'gain_at_out_eq_vcm': 126.751, 'gain_peak': 131.089, 'Iq_uA': 25.076}
{'corner': 'tt', 'temp': 125.0, 'vcm': 0.71, 'dv_at_out_eq_vcm_mV': -4.5, 'gain_at_out_eq_vcm': 87.923, 'gain_peak': 92.367, 'Iq_uA': 205.823}
{'corner': 'tt', 'temp': 27.0, 'vcm': 0.675, 'dv_at_out_eq_vcm_mV': -3.0, 'gain_at_out_eq_vcm': 114.069, 'gain_peak': 119.114, 'Iq_uA': 86.505}
{'corner': 'ff', 'temp': -40.0, 'vcm': 0.654, 'dv_at_out_eq_vcm_mV': -2.0, 'gain_at_out_eq_vcm': 118.068, 'gain_peak': 123.006, 'Iq_uA': 76.471}
{'corner': 'ss', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -3.0, 'gain_at_out_eq_vcm': 132.367, 'gain_peak': 138.68, 'Iq_uA': 28.002}
{'corner': 'ss', 'temp': 125.0, 'vcm': 0.717, 'dv_at_out_eq_vcm_mV': -7.5, 'gain_at_out_eq_vcm': 98.97, 'gain_peak': 101.7, 'Iq_uA': 276.414}
{'corner': 'tt', 'temp': -40.0, 'vcm': 0.656, 'dv_at_out_eq_vcm_mV': -2.5, 'gain_at_out_eq_vcm': 125.026, 'gain_peak': 130.744, 'Iq_uA': 48.012}
{'corner': 'tt', 'temp': 125.0, 'vcm': 0.715, 'dv_at_out_eq_vcm_mV': -7.0, 'gain_at_out_eq_vcm': 92.183, 'gain_peak': 94.561, 'Iq_uA': 348.331}
{'corner': 'tt', 'temp': 27.0, 'vcm': 0.676, 'dv_at_out_eq_vcm_mV': -4.5, 'gain_at_out_eq_vcm': 115.305, 'gain_peak': 119.607, 'Iq_uA': 156.567}
```
