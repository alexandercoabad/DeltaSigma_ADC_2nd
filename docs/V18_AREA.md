# 1.8 V 2x2 tile: area budget with real cell sizes (30 December 2026)

Layout of the 1.8 V top has not been started because this budget says the loop as simulated does not fit. Numbers are measured from generated cells where marked, otherwise estimated.

Tile 319.24 x 225.76 um = 72,073 um2. Decimator macro (1x1, clock generator included) 161.00 x 111.52 = 17,955 um2 (measured, GDS run #157). Power stripes (VGND, VDPWR) about 14 x 215 = 3,000 um2 reserved. Free for the analog part: about 51,100 um2.

| block | count | each (um2) | total (um2) | source |
|---|---|---|---|---|
| loop capacitors, Cs1 3.5 / Ci1 10 / Cs2 2 / Ci2 4 pF per side as 39 units of 0.5 pF (MIM 15.6 x 15.6 um, pitch 18.92 x 17.16, 10 columns x 4 rows) | 2 sides | 13,050 | 26,100 | generated with the `gen_cap_side.py` flow, slots only, no lane routing or margins |
| vcm capacitor 50 pF as MOS capacitor | 1 | about 7,000 | 7,000 | estimate: 8.4 fF/um2 oxide, 15 % less at vcm 0.7 V; not drawn |
| OTA, core 80 / 80 um at L 1.0, header 60, footer 20 | 4 | 1,393 | 5,572 | drawn: `ota_core` from the `ota80` generator with L = 1.0, Magic DRC 0, Netgen LVS match, both fault injections detected (34.31 x 40.60 um) |
| vcm replica (20 / 20 um, L 1.0) | 1 | about 900 | 900 | estimate from `vcm80` (685 um2 at L 0.5) |
| CMFB inverter (20 um core) | 4 | about 350 | 1,400 | estimate |
| CMFB sense resistor 1 MOhm | 4 | about 600 | 2,400 | estimate (500 squares of xhigh_po) |
| transmission gate 8 / 24 at L 0.15 | 20 | 57 | 1,140 | `tg16` (6.96 x 8.19 um) |
| StrongARM latch | 1 | 1,317 | 1,317 | `latch` |
| sum | | | about 45,800 | |

45,800 of about 51,100 um2 is 90 % before any routing channel, spacing between blocks or rectangular packing loss. In the 3.3 V tile the same kind of sum came to well under half. I do not expect a 90 % filled 2x2 tile to route.

## Ways out
1. Smaller capacitors (needs simulation first, workflow `dsm2-v18c`): loop capacitors x0.5 with 10 pF on vcm: about 14,600 (caps) + 1,700 (vcm) + 12,600 (rest) = 28,900 um2, 57 %. Loop capacitors x0.25: smaller still but the units get small. The 3.3 V loop kept 84 to 88 dB with x0.25 capacitors (single seeds, with OTA noise and mismatch at some corners); that says nothing about the 1.8 V loop, whose OTA has a different gain and swing.
2. Take the decimator out of the analog tile (separate digital tile, the 1x1 CIC3 already passes the flow). The analog tile then has about 71,000 um2 for 45,800 um2 plus the 900 um2 clock generator: 66 %. It costs a second tile, the clock phases stay in the analog tile, and the board has to carry the bit stream from one tile to the other.
3. Keep the caps and accept a tile with no routing room: not recommended.
