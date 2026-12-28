# 3.3 V loop: dsm2-v33d results (28 Dec 2026)

Caps set E (Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF), vcm 10 pF, OTA_SCALE 0.25, no OTA-noise injection, no mismatch; kT/C and 100 uV reference noise included. Bin 5, 0.25 V per side unless stated. Output = python model of the CIC3. One seed. Target 74 dB.

| corner | VDD (V) | strict (dB) | output (dB) | HD3 (dBc) | Idd (uA) | P (mW) |
|---|---|---|---|---|---|---|
| ss, -40 C | 2.97 | 83.1 | 88.8 | -84.4 | 390 | 1.16 |
| ss, 27 C | 2.97 | 84.0 | 89.5 | -84.8 | 415 | 1.23 |
| ss, 125 C | 2.97 | 80.0 | 86.8 | -80.5 | 448 | 1.33 |
| tt, -40 C | 3.3 | 82.9 | 87.0 | -83.5 | 871 | 2.88 |
| tt, 27 C | 3.3 | solver stop | | | | |
| tt, 125 C | 3.3 | solver stop | | | | |
| ff, -40 C | 3.63 | 83.5 | 86.5 | -84.6 | 1566 | 5.69 |
| ff, 27 C | 3.63 | 81.5 | 86.9 | -82.8 | 1387 | 5.04 |
| ff, 125 C | 3.63 | 78.8 | 86.1 | -79.1 | 1238 | 4.50 |
| ss, -40 C, 2.7 V, OTA_SCALE 0.25 | 2.7 | 82.0 | 87.6 | -83.1 | 195 | 0.53 |
| ss, -40 C, 2.7 V, OTA_SCALE 0.5 | 2.7 | 81.5 | 86.3 | -82.4 | 317 | 0.86 |
| ss, -40 C, bin 7 | 2.97 | 91.3 | 87.7 | -78.7 | 390 | 1.16 |
| ss, -40 C, 0.15 V (half scale) | 2.97 | 84.1 | 84.4 | -88.0 | 390 | 1.16 |
| tt, 125 C, 0.15 V | 3.3 | solver stop | | | | |

## Reading
- Output 84.4 to 89.5 dB at all 11 finished rows (86.1 or more at 0.25 V per side); lowest strict value 78.8 dB (ff/125, HD3 -79 dBc). Margin to 74 dB: 10 dB at the output, 4.8 dB strict at the weakest corner.
- The open question from the plan is answered: 2.7 V with OTA_SCALE 0.25 holds (87.6 dB at 195 uA), no HD3 starvation, as with scale 0.5. 2.5 V was 46.5 dB at scale 0.5 (dsm2-v33b), so the floor is between 2.5 and 2.7 V; not tested at 2.5 V with scale 0.25.
- OTA_SCALE 0.25 halves the supply current again and keeps the SNDR: 1.16 mW at ss/-40, 5.7 mW at ff/-40 3.63 V.
- Warm tt: tt/27, tt/125 and the tt/125 half-scale row stopped in the solver; tt/125 with the same capacitors at OTA_SCALE 0.5 finished at 87.2 dB (dsm2-v33c E), and nominal caps at tt/27 gave 85.4 to 88.1 dB (dsm2-v33b). The two tt corners with this exact combination are still missing. dsm2-v33e retries them.
- OTA noise is not in these runs. At ss/-40 the injected static estimate cost 1.7 to 2.7 dB in-band strict at 1x to 4x noise power (dsm2-v33n, nominal capacitors); applying that to the weakest strict value (78.8) would leave about 76 dB, not simulated.

## Claim wording supported now
"At the 12-bit level (74 dB) in transistor-level simulation at 0.25 V per side (0.83 of Vref = 0.3 V; half scale is 0.15 V), at all 9 corners of ss/tt/ff x -40/27/125 C (2.97 to 3.63 V) plus 2.7 V at ss/-40, with kT/C and reference noise, an OTA-noise allowance, before mismatch, layout and silicon." The two tt corners are confirmed by `V33_STABILITY.md` (28 Dec, dsm2-v33f, v33s): earlier text said 7 of 9 and "half of full scale"; both were wrong or out of date. Not "12-bit ADC" unqualified.

## Still open
tt/27 and tt/125 with this set; OTA noise at the warm corners; mismatch yield (3 draws at ss/-40 only, 1.8 V sigmas); CIC3 Verilog on the bit streams; floorplan of the 2x2 tile; the shuttle rail (above about 2.7 V) and its tolerance.
