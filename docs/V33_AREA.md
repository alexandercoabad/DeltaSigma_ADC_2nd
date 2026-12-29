# 3.3 V loop: the area question first (28 Dec 2026)

Status read from the files you sent: dsm2-v33 gives 85 to 90 dB output at ss/-40 C 2.97 V (the 1.8 V loop: 54 dB), HD3 -77 to -97 dBc, 8 of 10 jobs. tt/27 and ff/-40 aborted in the solver. dsm2-v33b (R, S, V, P) is written and not yet run.

## Why area is the next gate, not more corners
V33_REUSE.md estimates about 69,000 to 70,000 um2 without the 50 pF vcm capacitor against 72,100 um2 for the 2x2 tile with VAPWR, and the vcm capacitor adds about 36,000 um2. A loop that passes every corner but does not fit the tile cannot be taped out. At 730 um2/pF:
| item | now | um2 now | if smaller |
|---|---|---|---|
| vcm capacitor | 50 pF | about 36,500 | 10 pF: about 7,300; 5 pF: about 3,650 |
| loop capacitors, both sides | 2 x 19.5 pF = 39 pF | about 28,500 | x0.5: about 14,200; x0.25: about 7,100 |
These are the same 730 um2/pF used in V33_REUSE.md; the capacitor arrays are not laid out for these values.

## CIC3 macro update
The pruned and merged CIC3 (docs/CIC3_1X1.md) passed the 1x1 GDS flow: run #150, 168 flip-flops, utilisation 60.9 %, precheck 19 of 19, gl_test 5 of 5. The macro estimate of 14,000 to 15,000 um2 in V33_REUSE.md was made when only the 1x2 version had passed. As a 1x1 digital tile it is 161 x 111.5 = 17,955 um2 (core 16,493 um2); a custom-size macro could be smaller, but that has not been run. The cell area is the number to read from the run log.

## dsm2-v33c (10 jobs): how small can the capacitors get
Variants A to E at ss/-40 C 2.97 V and tt/125 C 3.3 V; expected values are written in the header of the workflow. Pass line: output SNDR above 74 dB, no clipping of out1 and out2, HD2 and HD3 not worse than about -75 dBc. The kT/C noise follows the capacitors (nfac, cs1, cs2), so the SNDR loss from small capacitors is included. Not included: OTA device noise inside the loop, mismatch (a smaller capacitor has worse matching), parasitics.

## Order
1. Run dsm2-v33c and dsm2-v33b together (25 jobs, independent).
2. Pick the capacitor set and OTA scale. Then the corner matrix, mismatch and the CIC3 RTL check (wave 2 of V33_PLAN.md), then the floorplan.
3. Check the shuttle rail (uses_vapwr) before the power budget.

## Update, 29 December: vcm capacitor and CMFB
dsm2-v33v/w (`V33_VCM_CAP.md`): at set E loop caps the output is 85.5 to 87.8 dB for cvcm = none, 1, 2 and 5 pF at ss/-40 C and tt/125 C, so the capacitor is taken as 2 pF, drawn as a thick-oxide MOS capacitor (`layout/moscap/`: 30.05 x 30.59 um = 919 um2, DRC, LVS and KLayout clean, extracted 1.95 pF at 1.65 V tt, `V33_LAYOUT_VCMCAP.md`). The CMFB half cell is laid out in a second, tighter revision (`V33_LAYOUT_CMFB.md`): 28.66 x 28.685 um = 822 um2 (first version 1,710, second 1,192), four halves 3,288 um2. The sums in this file change as follows:
| item | before | now |
|---|---|---|
| vcm capacitor | 10 pF, about 7,300 | 2 pF MOS, 919 (laid out) |
| 4 CMFB stages | about 2,000 (estimate) | 3,288 (laid out, 4 x 822) |
| set E sum | 46,100 to 49,900 (64 to 69 %) | 41,000 to 44,800 (57 to 62 %) |
| set C sum | 53,200 to 57,000 (74 to 79 %) | 48,100 to 51,900 (67 to 72 %) |
Sums of bounding boxes, before routing, as above. The tile still has to be placed: with the drawn block sizes of layout4 (loop capacitor arrays, TG arrays and OTAs as in `layout/floorplan/`) the blocks add up to about 48,000 um2 (66.6 % of the die, 72.5 % of the area left after the power stripes and the pin channel); a legal packing was found by a search only with the earlier CMFB and a 5 pF vcm capacitor, not yet with these cells.
