# 5-transistor OTA of tt-vco-adc: screen against the cold corner (27 December 2026)

Status: **inconclusive**. Not a negative result, and no full run was made.

## Question
Could the integrator OTA of tt-vco-adc (5T differential pair, NMOS input 48/3 um, PMOS mirror load 16/2, tail 8/2) replace the self-biased inverter OTA at ss/-40, 1.62 V?

## Static screen (`sim/ota5t_dc.py`, 40 uA tail, one run per corner)
| corner | input pair | input common-mode window | gain |
|---|---|---|---|
| ss/-40 | NMOS | 0.20 to 0.64 V | 85 to 185 |
| ss/-40 | PMOS | 0.36 to 0.90 V | 105 to 140 |
| tt/125 | NMOS | 0.60 to 0.84 V | about 220 |
| tt/125 | PMOS | 0.68 to 1.04 V | 134 to 147 |

Only the PMOS-input version has a window shared by both ends (0.68 to 0.90 V, 0.2 V wide). The NMOS-input windows do not overlap, so a fixed common mode cannot serve both.

## In the loop
PMOS-input 5T as the integrators and as the CMFB stage, fixed vcm from a divider (ratio 0.40, 0.45, 0.49). The ss/-40 aliveness run failed: the summing node did not hold vcm (0.15 to 0.30 V away) and the outputs ramped or railed. The cell alone is inverting with gain about 200 in a DC sweep, yet a resistor-feedback DC test gave contradictory results. Cause not found (wiring error in my netlist or the topology). The in-loop code is unfinished and is not shipped.

## Caveats
- tt-vco-adc passes its corners with this amplifier in a continuous-time loop; that says nothing about this switched-capacitor loop.
- One static run per corner, no mismatch.

## Suggested next step
Only if wanted: a hand-checked closed-loop unity-gain test of the cell at ss/-40, then follow `docs/LESSONS_TIME.md` (noiseless ss/-40 aliveness, then a warm corner, before any matrix).
