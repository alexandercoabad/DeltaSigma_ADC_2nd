# Why the 3.3 V loop fits the 2x2 tile (30 December 2026)

Question: how does the 3.3 V second-order loop fit the 2x2 Tiny Tapeout tile, when the 1.8 V loop as simulated would not? Short answer: its capacitors were made small in simulation first. The OTAs are not the reason.

## Block areas of the 3.3 V tile (placement of the 39 blocks, bounding boxes, no routing area)
Tile 319.24 x 225.76 um = 72,072 um2.

| block | count | total (um2) | share of tile |
|---|---|---|---|
| CIC3 decimator macro (1x1, with clock generator) | 1 | 17,955 | 24.9 % |
| capacitor arrays (set E, 4,824 um2 per side) | 2 | 9,650 | 13.4 % |
| OTA (OTA_SCALE 0.5, 50.93 x 41.11 um) | 4 | 8,373 | 11.6 % |
| CMFB blocks (inverter + 1 MOhm sense resistor) | 4 | 3,289 | 4.6 % |
| comparator | 1 | 2,701 | 3.7 % |
| level shifters, up | 4 | 1,959 | 2.7 % |
| switches 8 / 24 | 20 | 1,753 | 2.4 % |
| vcm replica | 1 | 957 | 1.3 % |
| vcm capacitor, 2 pF MOS | 1 | 919 | 1.3 % |
| level shifter, down | 1 | 208 | 0.3 % |
| sum | 39 | 47,764 | 66.3 % |

Without the decimator the rest is 55 % full.

## Why the capacitors are small
Set E is a quarter of the first sizing: Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF per side, 39 units of 0.125 pF. It was simulated before it was drawn: with small capacitors (x0.5 and x0.25) the loop kept 84.5 to 88.8 dB at ss/-40 C with OTA noise and random mismatch (`dsm2-v33m`; the warm corners stopped in the solver), and the vcm sweep gave 85.5 to 87.8 dB for 0, 1, 2 and 5 pF (`dsm2-v33v`, `dsm2-v33w`), so the vcm capacitor is 2 pF. All single seeds, no layout parasitics, no silicon.

## The 1.8 V loop as simulated
Sizing never reduced: 3.5 / 10 / 2 / 4 pF per side (19.5 pF) and 50 pF on vcm (a value from the single-ended fix). Drawn the same way: loop capacitors about 26,100 um2 (39 units of 0.5 pF per side, slots only), 50 pF vcm capacitor about 7,000 um2 (MOS, estimate), four OTAs 5,572 um2 (L 1.0, drawn and checked). All blocks about 45,800 um2 against about 51,100 um2 free next to the decimator macro: about 90 %. See `docs/V18_AREA.md` in the 1.8 V repository.

## What this shows and what it does not
- The area of this loop is set mostly by its capacitors. The 3.3 V OTAs are larger than the 1.8 V ones (2,093 against 1,393 um2 each) and the tile still fits.
- The 3.3 V loop reaches the 2x2 tile with room to route because its capacitors were reduced and checked in simulation first.
- It does not show that 3.3 V is smaller than 1.8 V by nature. The 1.8 V loop with small capacitors has not been simulated: the workflow `dsm2-v18c` (14 jobs) is written and has not been run. If it holds 74 dB at the five corners, the 1.8 V loop fits the same way.
- The block sizes are bounding boxes: routing space, power stripes and spacing are not in the 66 %. The tile does route and passes the precheck (run #202).
