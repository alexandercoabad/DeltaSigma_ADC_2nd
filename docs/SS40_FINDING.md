# ss/-40, tone bins 6 to 8, three seeds: strict SNDR, and the solver stop at bin 7 seed 1 (Actions `dsm2-ss40`, `dsm2-ss40fix`, 26 Dec)

Working point D, ss/-40, kT/C noise (nfac 2) and 100 uV reference noise, N = 8192, window-weighted mean, strict SNDR (only the tone's three bins are signal). Target 74 dB. Tables: `dsm2-ss40-summary`, `ss40fix-summary` (workflow artifacts).

| bin | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| 6 | 76.4 | 80.8 | 80.6 |
| 7 | 84.2 (second attempt) | 80.3 | 77.9 |
| 8 | 80.0 | 80.8 | 79.2 |

Nine runs, 76.4 to 84.2 dB, mean 80.0 dB; bin 1 at -94 to -104 dBc; no feedback mismatch; out1 minimum 0.234 to 0.245 V. The summary also lists a bin-7 run with seed 0 at 78.3 dB.

## The bin 7 seed 1 failure was a solver stop
`dsm2-ss40` first gave -5.1 dB for bin 7 seed 1 with the bit stream at -1 for 4337 clocks. A local re-simulation reproduced the bit stream exactly up to clock 3855 of the record and showed ngspice ending at clock 3983.47 of 8322 (at the p1 falling edge): the clock p1/p2, the input and every internal node were frozen from there. `run_dsm2.py` padded the rest of the record with the last value (`np.interp` holds it), which looked like an integrator lock-up. Before the stop the loop is normal.

`dsm2-ss40fix` probes (retry ladder off, one setting per job):
| solver setting | clock reached | result |
|---|---|---|
| default (gear, reltol 1e-4) | 3983 | stopped |
| `itl4=100 gmin=1e-11` | 8322 | complete |
| trapezoidal (`method=1`) | 8322 | complete |
| `reltol=2e-4 itl4=100 gmin=1e-11`, step T/400 | 1001 | stopped |

With the retry ladder the nine runs all complete (eight on the first attempt, bin 7 seed 1 on the second). The last ladder entry is the worst of the four and could be replaced by the trapezoidal setting.

Not shown: other corners in strict form; the other runs of `dsm2-ss40` are complete but only at ss/-40.
