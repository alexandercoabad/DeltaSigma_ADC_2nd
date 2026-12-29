# vcm capacitor sweep, dsm2-v33v and dsm2-v33w (29 Dec 2026)

Set E loop caps, OTA_SCALE 0.25, 0.25 V per side, bin 5, N=8192, seed 1, simulation only, one run per row.

## Output SNDR after the CIC3 (dB)

| cvcm | ss/-40, 2.97 V | tt/125, 3.3 V |
|---|---|---|
| 0 | 86.3 (v33v) | 85.5 (v33w) |
| 1 pF | 87.7 (v33w) | 86.2 (v33w) |
| 2 pF | 87.7 (v33v) | 86.8 (v33w) |
| 5 pF | 87.8 (v33w) | 86.4 (v33v) |

| run | solver attempt that completed (dtdiv) | strict in-band SNDR (dB) | output SNDR, 16-bit (dB) | spread min/max (dB) | HD3 (dBc) | Idd (uA) |
|---|---|---|---|---|---|---|
| tt/125 cvcm 0 | 7 (300) | 79.2 | 85.5 | 84.4 / 86.4 | -80.1 | 789 |
| tt/125 cvcm 1 pF | 8 (350) | 80.4 | 86.2 | 85.0 / 87.5 | -81.2 | 789 |
| tt/125 cvcm 2 pF | 6 (250) | 82.0 | 86.8 | 85.4 / 88.4 | -83.1 | 789 |
| ss/-40 cvcm 1 pF | 5 (150) | 82.1 | 87.7 | 86.6 / 89.2 | -83.2 | 390 |
| ss/-40 cvcm 5 pF | 8 (350) | 84.0 | 87.8 | 87.1 / 89.0 | -85.4 | 390 |


## Reading

- All eight rows are 11 to 14 dB above 74 dB. 5 pF to none costs about 1 to 1.5 dB at both corners. Strict in-band SNDR at tt/125 falls from 82.0 to 79.2 dB for 2 pF to 0 pF (HD3 -83 to -80 dBc). The tile uses a 2 pF MOS capacitor.
- Not covered: ff corners, mismatch, layout parasitics, more than one seed. A difference of about 1 dB is within seed and solver noise.

## The solver stops

dsm2-v33v: 3 of 8 jobs finished, 5 stopped (tt/125 at 0, 1, 2 pF; ss/-40 at 1 and 5 pF) on all four attempts of the retry ladder. The stops did not depend on cvcm. I reproduced one: it stops at clock 4816.52, the start of the p2 phase, and repeats exactly. I did not see ngspice's own message and the two edge-rate tests I started never finished, so the cause is not found. Workaround: 8 more max-step values (dtdiv 150, 250, 300, 350, 500, 600, 800, 1000) in sim/run_dsm2_fd.py. dsm2-v33w reran the five jobs; all finished, on attempts 7, 5, 8, 6 and 8. Rows that finished on different settings are comparable only to about 1 dB.
