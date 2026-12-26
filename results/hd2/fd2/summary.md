### Pseudo-differential loop with ideal CMFB, kT/C on both sides + 100 uV reference noise, seed 1. Single-ended control: tt/125 bin 7 73.7 dB, HD2 -74.1 dBc, SNDR without HD2 83.9 dB. dsm2-fd without CMFB: 52.7 dB.

| run | corner / T | strict SNDR (dB) | HD2 at 2M (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | out2 low / high rail fraction | mean Idd (uA) | attempts |
|---|---|---|---|---|---|---|---|---|
| fd_cm1e3 | tt / 125.0 | 86.8 | -94.6 | 87.5 | -100.6 | 0.00 / 0.00 | 1079 | [(5185.21, False), (8322.0, True)] |
| fd_cm2e4 | tt / 125.0 | 62.5 | -68.6 | 63.8 | -76.8 | 0.51 / 0.00 | 942 | [(3694.2, False), (8322.0, True)] |
| fd_cm2e4_mmcs1 | tt / 125.0 | 61.3 | -64.6 | 64.1 | -78.0 | 0.50 / 0.00 | 942 | [(8322.0, True)] |
| fd_cm2e4_mmcs3 | tt / 125.0 | 63.3 | -71.4 | 64.0 | -76.9 | 0.50 / 0.00 | 943 | [(8322.0, True)] |
| fd_cm2e4_mmota2 | tt / 125.0 | 65.5 | -70.2 | 67.3 | -83.2 | 0.49 / 0.00 | 968 | [(8322.0, True)] |
| fd_cm2e4_mmref1 | tt / 125.0 | 58.5 | -63.9 | 59.9 | -91.3 | 0.49 / 0.00 | 943 | [(8322.0, True)] |
| fd_cm2e4_ss125_b7 | ss / 125.0 | 65.0 | -78.1 | 65.2 | -84.1 | 0.49 / 0.00 | 736 | [(8322.0, True)] |
| fd_cm2e4_ss40_b7 | ss / -40.0 | 85.0 | -88.6 | 87.5 | -109.0 | 0.00 / 0.00 | 82 | [(722.2, False), (8322.0, True)] |
| fd_cm2e4_tt27_b9 | tt / 27.0 | 66.1 | nan | nan | -105.3 | 0.41 / 0.00 | 426 | [(8322.0, True)] |
| fd_cm5e5 | tt / 125.0 | 54.8 | -60.0 | 56.4 | -72.3 | 0.61 / 0.00 | 908 | [(8322.0, True)] |
| se_ctrl | tt / 125.0 | 73.7 | -74.1 | 83.9 | -94.2 | 0.00 / 0.00 | 628 | [(8322.0, True)] |

Rail fractions near 0 mean the common mode is held; dsm2-fd without CMFB had 0.64 low for out2.
