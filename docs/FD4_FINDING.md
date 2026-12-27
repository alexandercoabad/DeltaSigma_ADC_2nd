# Differential loop with a transistor common-mode feedback (dsm2-fd4, 27 Dec 2026) and the ss/-40 dead state

Simulation only. Point D with the L 1.0 / W 80 OTA, 16x switches, 50 pF on vcm, StrongARM latch; tone bin 7, 0.15 V per side, N = 8192, kT/C + 100 uV reference noise, one seed. Strict SNDR. Feedback: sense resistors cm_rs 5 Mohm, inverter width cmfb_w 20 um (`sim/dsm2_fd.py`). All 12 records are complete (8322 clocks, no retry, longest equal-bit run 4 to 13 except 10 in fd4_w10); I recomputed the strict SNDR from the saved bit streams and it matches the table.

| run | strict SNDR (dB) | HD2 (dBc) | SNDR without HD2 (dB) | Idd (uA) |
|---|---|---|---|---|
| fd4_w20 (main, tt/125) | 86.8 | -96.0 | 87.4 | 809 |
| fd4_a25 (0.25 V) | 88.1 | -96.1 | 88.9 | 808 |
| fd4_L05_w20 (L 0.5 OTA) | 86.4 | -90.1 | 88.7 | 1499 |
| fd4_ss125 (1.62 V) | 84.8 | -92.8 | 85.6 | 274 |
| fd4_ssm40 (1.62 V) | 87.1 | -93.9 | 88.2 | 11 |
| fd4_ttm40 | 81.0 | -84.5 | 83.5 | 119 |
| fd4_tt27_b9 (bin 9) | 84.2 | -96.7 | 84.5 | 371 |
| fd4_mmota2 (OTA +2 %) | 82.7 | -89.1 | 83.9 | 808 |
| fd4_w10 (CMFB 10 um) | 73.3 | -79.5 | 74.5 | 751 (out2 low rail 28 % of cycles) |
| fd4_w40 (CMFB 40 um) | 84.8 | -97.3 | 85.0 | 944 |
| fd4_w20_rs1e6 (1 Mohm) | 86.3 | -94.8 | 87.0 | 809 |
| fd4_w20_rs2e7 (20 Mohm) | 83.4 | -87.7 | 85.4 | 809 |

No file from fd4_w20_rs5e5 and fd4_mmcs3 (repeated in dsm2-fd5). Version 1 (500 kohm resistors, results/hd2/fd4_v1) and the behavioural stand-in (results/hd2/fd3) are in the repo for comparison.

## Reading
- Differential with a real feedback circuit: 81.0 to 87.1 dB at all corners that ran, HD2 -84.5 to -96.7 dBc against -71 to -77 dBc single-ended; 0.25 V gives 88.1 dB against 71.2 dB single-ended (same OTA).
- 10 um is too weak in the loop; 40 um is no better than 20 um (and 944 uA). 1 Mohm is as good as 5 Mohm at tt/125; 20 Mohm costs 3.4 dB.
- tt/-40 is the least margin (81.0 dB, HD2 -84.5 dBc, bin 1 -94.5 dBc). ss/-40 at 1.62 V works at 11 uA; mechanism not verified, one seed.
- Supply current 808 uA against 338 uA single-ended with the same OTA at tt/125 (2.4x).
- Not shown: feedback-circuit device noise, area and layout, Monte Carlo mismatch, the resistor value for layout (5 Mohm is about 2500 squares each; dsm2-fd5 runs 1 and 2 Mohm at the cold corners).

## Why the single-ended L 1.0 loop is dead at ss/-40, 1.62 V (dsm2-reset, dsm2-ss40dead; summaries in results/hd2/reset and results/hd2/ss40dead)
- 16 runs (ss/-40 and ss/125 at 1.62 V, reset 0 / 8 clocks, four initial states): ss/125 all alive (78.0 to 81.3 dB strict), ss/-40 all dead (Idd 0, both outputs on the low rail, bits constant). Not a start-up trap; the reset does not help.
- Six variants at ss/-40 or tt/-40, 1.62 V: L 0.5 OTA, tt/-40, input 0.05 V, input 0.10 V, ci1 17 pF, ci1 27 pF: all dead (vcm replica 0.55 to 0.58 V, out1 within -0.01 to +0.05 V). At 1.8 V and ss/-40 the L 1.0 loop lives but gives 32.3 dB at 19 uA (out1 on a rail 29 % of the time, out2 59 %).
- So the supply decides, not overload or the start-up state. Hypothesis (not shown by a DC analysis): the diode-connected replica and the OTA sit near threshold at slow, cold, low supply, so the gain collapses. The transistor CMFB version survives this corner.

## Integrator capacitors do not fix HD2 (dsm2-hd2h, results/hd2/hd2h)
tt/125, bin 7, strict: ci1 22 pF at 0.15 V 79.8 dB / -80.6 dBc; ci1 27 pF 74.9 / -75.5; at 0.20 V ci1 17 pF 73.5 / -73.6 (ci1 10 pF: 73.9 / -74.1); at 0.25 V ci1 17 pF 70.9 / -71.0 and ci1 27 pF 71.4 / -71.5 (ci1 10 pF: 71.2 / -71.3); ci1 17 + ci2 6 pF 77.2 / -77.8. At 0.20 and 0.25 V HD2 is the same for ci1 of 10, 17 and 27 pF within 0.5 dB although the out1 swing differs (0.77 to 1.10 x Vref); at 0.15 V the effect is not monotonic. Single seeds: differences of 1 to 3 dB are not resolved.
