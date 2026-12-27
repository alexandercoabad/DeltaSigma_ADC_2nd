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
