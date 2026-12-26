### Tone bin 7, kT/C + 100 uV reference noise, seed 1

| run | input (V) | strict SNDR (dB) | HD2 at bin 14 (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | attempts (end clock, complete) |
|---|---|---|---|---|---|---|
| amp0p050 | 0.05 | 78.1 | -83.6 | 79.5 | -90.0 | [(8322.0, True)] |
| amp0p075 | 0.075 | 77.5 | -81.1 | 80.1 | -89.1 | [(268.1, False), (8322.0, True)] |
| amp0p100 | 0.1 | 76.4 | -77.2 | 83.8 | -99.3 | [(8322.0, True)] |

HD2 should fall 6 dB for each halving of the amplitude if it is second-order distortion of the signal.
