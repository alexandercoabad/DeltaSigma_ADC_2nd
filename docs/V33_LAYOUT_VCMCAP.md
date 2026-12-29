# vcm MOS capacitor, 2 pF (29 Dec 2026)

Replaces `cap_vcm` (MIM, 6,342 um2 for 10 pF, met5 lanes). Basis: `V33W_RESULTS.md`: cvcm 0 to 5 pF all give 85.5 to 87.8 dB output SNDR at ss/-40 and tt/125 (1 to 2 pF within 1 dB of 5 pF); you chose 2 pF.

**Cell `moscap_2p`**: thick-oxide `nfet_g5v0d10v5`, gate = vcm, source, drain and bulk = gnd; 6 fingers of W 28 / L 4 um in one guard ring. Parametric generator `make_moscap.tcl` (W, L, NF, NR rows). Pins `vcm`, `gnd` on metal2 (left bus gnd, right bus vcm). Size 30.05 x 30.59 um = 919 um2 (GDS bounding box). Metal1 to metal2 only; no met3, met4 or met5.
A 1 pF variant (W 28, L 4, NF 3) is 17.18 x 30.59 = 525 um2.

## Checks (`bash build.sh`, all run)
- Magic DRC 0; KLayout `sky130A_mr.drc` FEOL 0, BEOL 0, offgrid 0 items.
- LVS (Netgen) PASS against one device w=28 l=4 m=6. Fault checks on this cell: w=24, m=5 (one finger missing), gate tied to gnd, bulk on vcm: all four FAIL (detected).
- Capacitance of the extracted netlist (ngspice, small-signal 100 kHz, 2 pF cell, gate area 672 um2): tt/27 1.957 pF at Vg 1.65 V (2.91 fF/um2 of gate area); ss/-40 1.911; ss/125 1.893; ff/-40 2.026; ff/125 2.007; tt/125 1.947. Vg 0.8 V (bottom of the range) gives 1.80 to 1.94 pF, 2.1 V gives 1.91 to 2.04 pF. So the voltage dependence over 0.8 to 2.1 V is under 4 %, and the nominal value is 1.95 pF, not 2.0.

## Not covered
Gate leakage; the capacitance below 0.8 V (accumulation) if vcm ever falls there; noise and settling of the cap's channel resistance (L 4 um fingers, estimated about 1 ns time constant, not simulated); the loop was not re-simulated with this cap (its voltage dependence is under 4 %, but v33w used an ideal capacitor); RC extraction; matching with the replica; Tiny Tapeout-level checks.
Area: 919 um2 gives 2.9 fF/um2 of gate area but 2.1 fF/um2 of cell area; the guard ring, end diffusion and the two m2 buses take the rest.
