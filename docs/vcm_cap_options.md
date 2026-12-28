# vcm capacitor: options (29 Dec 2026)

Problem (layout4 floorplan v1.2): cap_vcm 10 pF = 6,342 um2 (1.6 fF/um2 including the unit array overhead) is the largest block; with 10 pF no legal packing was found, with 5 pF (about 3,200 um2) two of four seeds packed.

## 1. Use a MOS capacitor (no new simulation needed)
The vcm node is a DC node (about 1.6 V, set by the replica), so the capacitor need not be a linear MIM. A thick-oxide nfet with gate on vcm and source, drain and bulk on gnd works as an inversion-mode capacitor.
ngspice check (sky130A models, `sky130_fd_pr__nfet_g5v0d10v5`, W = L = 10 um, source, drain and bulk grounded, small-signal at 1 kHz): gate capacitance 2.87 fF/um2 at Vg = 1.65 V (tt), 2.81 fF/um2 at 1.0 V, 2.92 fF/um2 at 3.3 V; ss at 1.0 V: 2.70 fF/um2.
- 10 pF: about 3,500 um2 of gate area (before taps and spacing); 5 pF: about 1,750 um2; 2 pF: 700 um2. About 1.8 times denser than the current array (1.6 fF/um2), and no met5, which the tile does not allow anyway.
- Caveats: this is a model value, not a layout (no taps, guard ring, spacing); gate leakage and the cap's own voltage dependence are small at a DC node but not simulated in the loop; the capacitance drops if vcm falls under the threshold (about 1 V at ss), which the replica keeps away from. Do not take this as a signed-off number.

## 2. Make it smaller: dsm2-v33v
dsm2-v33c reached 5 pF only, with the loop caps at x1 and x0.5; 50 pF to 5 pF changed the output by 0 to 1 dB. New workflow `dsm2-v33v.yml` (8 jobs, set E loop caps x0.25, OTA_SCALE 0.25) sweeps cvcm = none, 1, 2, 5 pF at ss/-40 C 2.97 V and tt/125 C 3.3 V. What to read: output SNDR against 74 dB and against the 5 pF row; HD2/HD3; swing; whether a run without the capacitor starts and finishes. A result of 1 or 2 pF with a MOS cap would be 350 to 700 um2 instead of 6,342.
Open before the result: the replica's own stability and noise on vcm without a capacitor, mismatch, and the CMFB (separate loop, not on vcm).

## 3. Order
Run dsm2-v33v; if 2 pF holds (about 3 dB or less from 5 pF at both corners), draw 2 pF as a MOS cap and drop cap_vcm from the floorplan. If only 5 pF holds, use a MOS cap of 5 pF (about 1,750 um2) instead of the MIM array (about 3,200 um2). 10 pF MIM is not needed on the evidence of v33c.
