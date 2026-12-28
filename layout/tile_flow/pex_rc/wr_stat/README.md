# Wire-resistance effect on the tile SNDR, paired statistic (1-2 Dec)

> **The table below is the FULL-SIZE tile.** Half-size tile (19 Dec 2026, `../results/wr_rcs_bin*.json` and `wr_rcs0_bin*.json`): bins 5, 6, 7, 8, 9, 10, 11, 13: rcs 48.10, 51.35, 51.41, 53.56, 68.22, 59.44, 61.89, 62.15; rcs0 45.68, 49.00, 49.66, 50.65, 63.10, 53.70, 61.15, 65.62; difference +2.42, +2.35, +1.75, +2.91, +5.12, +5.74, +0.74, -3.47; mean +2.19 dB, SD 2.83, SE 1.00, p = 0.064, 95 % interval -0.17 to +4.56 dB, positive in 7 of 8.

Tile modulator, TT, 10 GOhm out-g leak, method=gear, N = 4096, A = 0.4 V. For each of 8 coherent tones (FFT bins 5, 6, 7, 8, 9, 10, 11, 13) the same bench ran on `rcs` (Magic extresist, 604 resistors) and on `rcs0` (the same resistors set to 1 mOhm). `python3 pairs.py results` prints the table.

| bin | rcs | rcs0 | diff |
|---|---|---|---|
| 5 | 48.37 | 45.47 | +2.90 |
| 6 | 51.88 | 48.35 | +3.53 |
| 7 | 51.99 | 47.07 | +4.92 |
| 8 | 53.35 | 48.89 | +4.46 |
| 9 | 59.67 | 58.74 | +0.93 |
| 10 | 57.00 | 58.18 | -1.18 |
| 11 | 61.69 | 58.21 | +3.48 |
| 13 | 62.35 | 68.79 | -6.44 |

Mean difference +1.57 dB, SD 3.8, SE 1.34, paired t p = 0.28, 95 % interval -1.6 to +4.8 dB, positive in 6 of 8. Single-run SNDR varies by 5 dB (rcs) and 8 dB (rcs0) SD across tones.

Reading: no sign that wire resistance lowers SNDR; a mean degradation larger than about 1.6 dB is excluded at 95 %, a smaller one cannot be seen with 8 pairs. The 2.5 mV input offset from `wr_delta.py` is the only identified effect. `rcs0` is the noisier of the two netlists and a stiff-matrix artefact of the 1 mOhm resistors is possible. The batch was restarted twice after the process was killed; finished runs are kept.
