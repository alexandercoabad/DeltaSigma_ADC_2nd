# 3.3 V loop: how small can the vcm capacitor be? (29 Dec 2026)

Why: the layout4 floorplan (v1.2) had cap_vcm at 10 pF = 6,342 um2 (about 1.6 fF/um2, MIM array), the largest block, and no legal packing was found with 10 pF (with 5 pF, 2 of 4 seeds packed). dsm2-v33c had gone down to 5 pF only, and only with loop caps x1 and x0.5.

## Simulation: dsm2-v33v and dsm2-v33w
Set E loop caps (Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF), OTA_SCALE 0.25, 0.25 V per side (0.83 of Vref = 0.3 V; half scale is 0.15 V), tone bin 5, N = 8192, OTA noise at the default kT/C + 100 uV reference model, no mismatch, seed 1, ss/-40 C 2.97 V and tt/125 C 3.3 V. v33v (8 jobs) finished 3; the other 5 stopped in the solver and were rerun in dsm2-v33w with eight extra max-step variants in the retry ladder (`sim/run_dsm2_fd.py`); same netlist and stimulus. All 8 points finished (0 latch mid-level events, 0 feedback mismatches).

Output SNDR, 16-bit word after the CIC3, median of 16 phases (dB):
| cvcm | ss/-40 C | tt/125 C |
|---|---|---|
| none | 86.3 | 85.5 |
| 1 pF | 87.7 | 86.2 |
| 2 pF | 87.7 | 86.8 |
| 5 pF | 87.8 | 86.4 |

Strict in-band SNDR (dB) and HD3 (dBc):
| cvcm | ss/-40 strict / HD3 | tt/125 strict / HD3 |
|---|---|---|
| none | 81.1 / -82.5 | 79.2 / -80.1 |
| 1 pF | 82.1 / -83.2 | 80.4 / -81.2 |
| 2 pF | 81.4 / -82.8 | 82.0 / -83.1 |
| 5 pF | 84.0 / -85.4 | 80.8 / -81.2 |

Idd 390 uA (ss/-40) and 789 uA (tt/125), the same for all cvcm; diff out2 swing 0.92 to 0.98 of Vref (no clipping); HD2 -92 to -98 dBc.

Reading: the output is 85.5 to 87.8 dB everywhere, 11 to 14 dB above 74 dB. Removing the capacitor costs about 1 to 1.5 dB and makes HD3 up to about 3 dB worse; 1 pF and 2 pF are within about 1 dB of 5 pF. A single run per point, so differences under about 1.5 dB are not resolved (the v33v and v33w rows ran on different solver settings; tt/125 strict goes 79.2, 80.4, 82.0 with 0, 1, 2 pF but the 5 pF row is 80.8). Not covered: ff corner, mismatch, the replica's own stability and noise on vcm without a capacitor, extraction. Raw files: `v33v-ALL-RAW`, `v33w-ALL-RAW` artifacts (log.txt of v33w_2p_tt125: 6 solver attempts, the 6th complete).

## Which capacitor
- The vcm node is a DC node (about 1.7 V in these runs), so the capacitor need not be a linear MIM. A thick-oxide nfet with the gate on vcm and source, drain and bulk on gnd works as an inversion-mode capacitor. ngspice (sky130A, `sky130_fd_pr__nfet_g5v0d10v5`, W = L = 10 um, 1 kHz small signal): 2.87 fF/um2 at Vg = 1.65 V (tt), 2.81 at 1.0 V, 2.92 at 3.3 V; ss at 1.0 V 2.70 fF/um2. This is about 1.8 times the density of the cap_vcm array.
- Recommendation: **2 pF as a MOS capacitor**, about 700 um2 of gate; laid out on 29 Dec as 919 um2 with guard ring and buses (`V33_LAYOUT_VCMCAP.md`), instead of 6,342 um2 of 10 pF MIM. 1 pF is the lower bound; no capacitor passes the 74 dB line with margin in these runs but costs HD3, and I would not rely on it before the replica is checked.
- Caveats: model value, no taps/guard/spacing; gate leakage and the voltage dependence are small at a DC node but not simulated in the loop; the capacitance falls if vcm drops under the threshold (about 1 V at ss), which the replica keeps away from.

## Effect on the area (arithmetic, not a placement)
- `V33_AREA.md` / `V33_FLOORPLAN.md` budget: vcm 7,300 (10 pF at 730 um2/pF) becomes 919 (laid out); the four CMFB stages 2,000 (estimate) become 3,288 (laid out, 4 x 822 um2, `V33_LAYOUT_CMFB.md`, second revision). Set E: 41,000 to 44,800 um2 = 57 to 62 % of the 72,100 um2 tile (was 64 to 69 %). Set C: 48,100 to 51,900 = 67 to 72 %.
- With the real block sizes of layout4 (CMFB second revision 822 um2 each, vcm MOS capacitor 919 um2): about 48,000 um2 = 66.6 % of the die, 72.5 % of the usable area. No packing was run with these cells.

## Next
Done 29 Dec: the 2 pF MOS capacitor is drawn (`layout/moscap/`, Magic DRC 0, LVS pass, KLayout 0, extracted 1.95 pF at 1.65 V tt, 1.89 to 2.03 pF over six corners). Still to do: remove cap_vcm from the floorplan; check the vcm replica with the capacitor in the extracted loop; add an ff corner and mismatch to the sweep if the margin is to be claimed.
