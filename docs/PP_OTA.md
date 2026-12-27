# Push-pull OTA with a mirror-set current (started 27 Dec 2026; no loop result yet)

## Why
The common-source stage with a fixed PMOS current-source load (`docs/CS_OTA_FINDING.md`, closed) held the current constant but lost the integrator-2 common mode to the low rail at the warm corners (out2 about 0.4 V below vcm at tt/125) and had HD3 -31 dBc at ss/-40 that grew with current. Its transfer curve is one-sided: only the NMOS gm acts on the signal. The inverter is push-pull, which gave the symmetric swing, but its stack needs Vgs(N) + Vsg(P) inside the supply (1.3 uA per OTA at ss/-40, 1.62 V).

## Stage (sim/dsm2_fd.py, option `pp_cc` together with `ota_cs`)
- NMOS driver, W = OTA_WN, L = OTA_L, gate = summing node, source on ground.
- PMOS, W = `cs_wp`, L = `cs_l`, source on vdda; its gate follows the NMOS gate through a coupling capacitor `pp_cc` (F per unit scale) and is biased at the mirror node `vbp` through a 10 GOhm leak.
- Mirror: diode-connected PMOS (1/8 of the load) fed by the current sink of `ota_cs`/8 (ideal sink in this step; `ref_r` gives the resistor reference).
- DC: the PMOS carries the mirror-set current; the NMOS settles where it carries the same current (self-bias leak out to gate). The stack is Vds(N) + Vsd(P).
- Signal: gain = gm_n + alpha x gm_p (alpha = Cc / (Cc + Cgate of the PMOS)), so the swing is symmetric as in the inverter.
- The vcm replica and the CMFB stages use the same cell (the CMFB ones scaled by `cmfb_w`).

## Static check (sim/pp_ac.py: one stage, self-biased by the leak, 1 kHz, ideal sink, 40 uA, NMOS 80/1.0, PMOS 40/1.0, 3 pF)
| corner | current-source load, gain | push-pull, gain | out = gate (V) | supply current (uA, stage + 1/8 reference branch) |
|---|---|---|---|---|
| ss/-40, 1.62 V | 157 | 215 | 0.664 | 40.5 |
| ss/125, 1.62 V | 126 | 179 | 0.563 | 42.1 |
| tt/27, 1.8 V | 150 | 210 | 0.598 | about 40 |
| tt/125, 1.8 V | 128 | 183 | 0.538 | 40.9 |
| ff/125, 1.98 V | 128 | 185 | 0.514 | 40.2 |
| ff/-40, 1.98 V | 160 | 226 | 0.620 | 38.2 |
The current stays within 38 to 42 uA and the gain is 40 % higher than the current-source load at every corner. This is a single-stage static AC check, not a loop result; the earlier static checks did not predict the loop (CS_OTA_FINDING.md).

## Status
- Workflow `dsm2-pp` (12 jobs, N = 8192, same conditions as dsm2-cs so the tables compare): written and sent, NOT run. Two local 128-clock runs (tt/125, ss/-40) started without a netlist error but had not finished after about 5 minutes of CPU, so the loop has not been seen to run to a result.
- Open: whether the PMOS gate coupling (3 pF at one scale, 1.5 and 6 pF variants in the workflow) leaves a common-mode or settling problem; area of the coupling capacitors (3 pF per OTA, 4 stages); the 10 GOhm leak on the PMOS gate; noise; mismatch; a real reference (the ideal sink is used).
- Comparison to make once the runs exist: output SNDR and HD3 against dsm2-cs (ff/-40 71.9, tt/27 68.4, tt/125 64.3, ss/125 62.6, ss/-40 40.3) and the inverter loop (tt/125 87.2, ss/125 87.9, ff/125 84.8, ss/-40 54.0).
