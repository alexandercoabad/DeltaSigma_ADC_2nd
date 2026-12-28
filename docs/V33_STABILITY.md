# Solver stops at the warm 3.3 V corners: dsm2-v33f and dsm2-v33s (28 December 2026)

Setting: caps set E (0.875 / 2.5 / 0.5 / 1 pF), vcm 10 pF, OTA_SCALE 0.25, 3.3 V, 0.25 V per side (0.83 of Vref), tone bin 5, N = 8192, kT/C and reference noise, one run per row. Output = python CIC3 model, median of 16 phases.

## Question

Earlier tt/27 and tt/125 results depended on the solver: default tolerances gave 87.3 and 84.8 dB, loose tolerances 78.9 and 80.9, trapezoidal 78.9 and 72.6 (integrator-2 swing 2.2 to 2.5 Vref, not physical). Some runs also stopped with 'timestep too small' at random clocks on all four retry settings (dsm2-v33, v33m, v33n, v33f).

## dsm2-v33f: seeds and half time step, default tolerances (6 of 8 finished)

| Corner | Runs | Output (dB) | Strict (dB) |
|---|---|---|---|
| tt/27 | seeds 3, 4, dtdiv 400 seed 1 | 87.7, 86.7, 87.4 | 81.4, 81.6, 82.5 |
| tt/125 | seeds 4, dtdiv 400 seeds 1, 2 | 85.5, 85.9, 84.3 | 80.0, 79.7, 78.4 |

Seeds and time step move the output by at most 1.6 dB and agree with the first default-tolerance runs (87.3, 84.8). tt/125 seed 3 and tt/27 dtdiv 400 seed 2 stopped on all four settings.

## dsm2-v33s: a tiny capacitance at every node (10 of 11 finished)

`sim/run_dsm2_fd_x.py` adds `ncap=` (explicit C on the OTA outputs and integrator virtual grounds), `cshunt=` (ngspice option CSHUNT, a capacitor from every node to ground) and `rshunt=`.

| Run | Result |
|---|---|
| tt/125 seed 3, no option | aborted at clocks 4423, 954, 8205, 585: identical to v33f, so the stops are deterministic, a property of the netlist |
| tt/125 seed 3, cshunt 1 fF / 10 fF / ncap 5 fF / rshunt 1e12 | finished: output 85.9 / 85.7 / 86.8 / 86.3, strict 80.2 / 79.9 / 79.8 / 80.2 |
| tt/27 dtdiv 400 seed 2, cshunt 1 fF / ncap 5 fF | finished: output 87.0 / 86.8, strict 81.0 / 81.5 |
| tt/125 seed 4, cshunt 1 fF | output 84.6, strict 80.1 (without the option, v33f: 85.5, 80.0) |
| tt/125 OTA noise (ota_vn 1), seed 1: no option / cshunt 1 fF / ncap 5 fF | output 84.8 / 84.3 / 84.2, strict 80.3 / 79.2 / 80.1 |

Neutrality: 0.9 dB (seed 4) and at most 0.6 dB (noise run). Some jobs finished only on a later retry setting (gear with reltol 2e-4 and half step, or trapezoidal); the integrator-2 swing is 0.89 to 0.97 Vref in all, not the 2.2 to 2.5 of the trapezoidal artefacts.

## What to say

- The default-tolerance tt results hold (tt/27 86.7 to 87.7 dB, tt/125 84.2 to 86.8 dB at the output, strict 78.4 to 82.5); the loose and trapezoidal values are artefacts, shown for the trapezoidal runs by the swing and not shown for the loose ones.
- Runs that need `cshunt`, `ncap` or `rshunt` to finish are results of the loop with a 1 fF node capacitance (0.1 to 0.2 % of the 0.5 to 1 pF capacitors). Say so wherever they are quoted.
- Not done: the small-capacitor tt/125 runs with OTA noise and mismatch (all six stopped in v33m). With OTA noise alone tt/125 finishes, so the mismatch parameters are involved. Next: rerun those draws with `cshunt=1e-15`.
