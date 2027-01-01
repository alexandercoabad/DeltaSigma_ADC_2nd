# Clock phases at 3.3 V: generator, up shifters and switch loads (1 Jan 2027)

**What was open.** The six phases come from the 1.8 V standard-cell generator `clkgen_sc` through four 1.8 V to 3.3 V up shifters (`up`: p1a, p1, p2, cc; the complements p1ab, p1b, p2b are the shifters' second outputs). Skew and non-overlap at 3.3 V had not been simulated, and the loop runs use ideal phases.

## Bench (`sim/clk33/tb_clk33.py`, ngspice, PDK models)
- `clkgen_sc` (netlist of the hardened generator, `sclib.spice` cells) at VDDL, 1.024 MHz clock with 1 ns edges.
- The four `up` cells as in the tile netlist (`blocks.spice`, taken from the LVS-clean tile schematic) at VDDA; input load 20 fF of wire on each 1.8 V line.
- Loads: the 16 transmission gates of the loop that are on the phases (real `tg` devices, 8 um nfet and 3 x 8 um pfet, terminals held at VDDA/2), plus the wire capacitance of the phase nets from the tile extraction (`sim/pex/pex1_nets.csv`).
- A transmission gate conducts while its nfet gate (phase) or its pfet gate (complement) is on. Two criteria: thresholds at 50 % of VDDA for both gates, and a gate threshold of VDDA/2 + 1.2 V for the nfet and VDDA/2 - 1.2 V for the pfet (source at mid supply, body effect; set with `VT`). The gap is the time between the last turn-off of one phase and the first turn-on of the next, both gates of the phase considered.

## Result (14 runs: `sim/clk33/sweep.jsonl`, `sweep.sh`)
Times in ns; one cycle after start-up.

| corner | temp | VDDA | VDDL | wire C | gap p2 to p1a (50 %) | gap p1 to p2 (50 %) | p1a opens before p1 | gap p2 to p1a (Vt) | gap p1 to p2 (Vt) | cc after p2 falls |
|---|---|---|---|---|---|---|---|---|---|---|
| tt | 27 C | 3.30 | 1.80 | yes | 0.37 | 2.19 | 2.99 | 2.28 | 3.79 | 20.4 |
| ss | 125 C | 2.97 | 1.62 | yes | 1.41 | 4.66 | 5.95 | 5.54 | 8.28 | 38.3 |
| ss | -40 C | 2.97 | 1.62 | yes | 2.54 | 4.99 | 5.76 | 5.50 | 7.59 | 36.6 |
| ss | 125 C | 3.63 | 1.62 | yes | 1.70 | 5.19 | 5.90 | 4.81 | 8.22 | 37.8 |
| ss | -40 C | 3.63 | 1.62 | yes | 2.74 | 5.49 | 5.70 | 5.04 | 7.80 | 36.2 |
| ff | -40 C | 3.63 | 1.98 | yes | 0.24 | 1.41 | 1.94 | 1.27 | 2.25 | 14.0 |
| ff | 125 C | 3.63 | 1.98 | yes | 0.49 | 1.22 | 2.06 | 1.17 | 2.50 | 14.5 |
| ff | -40 C | 2.97 | 1.98 | yes | 0.13 | 1.27 | 1.95 | 1.57 | 2.32 | 14.2 |
| ff | 125 C | 2.97 | 1.98 | yes | 0.40 | 1.02 | 2.07 | 1.60 | 2.71 | 14.7 |
| ss | 125 C | 2.97 | 1.98 | yes | 1.20 | 2.17 | 3.78 | 3.09 | 4.83 | 24.8 |
| ff | -40 C | 3.63 | 1.62 | yes | 1.23 | 2.78 | 3.11 | 2.49 | 3.99 | 22.7 |
| sf | 27 C | 3.30 | 1.80 | yes | 0.54 | 2.54 | 3.70 | 2.87 | 4.23 | 25.1 |
| fs | 27 C | 3.30 | 1.80 | yes | 0.28 | 2.16 | 2.71 | 2.11 | 3.93 | 18.5 |
| tt | 27 C | 3.30 | 1.80 | no | 0.91 | 2.41 | 3.09 | 2.36 | 3.62 | 20.2 |

- Every gap is positive in all 13 corner and supply combinations with wire capacitance (five process corners, -40 to 125 C, VDDA 2.97 to 3.63 V, VDDL 1.62 to 1.98 V, including the mixed extremes). The smallest with the 50 % criterion is 0.13 ns (ff, -40 C, VDDA 2.97 V, VDDL 1.98 V, p2 to p1a) and 1.02 ns for p1 to p2; with gate thresholds the smallest is 1.17 ns (p2 to p1a, ff, 125 C, VDDA 3.63 V, VDDL 1.98 V).
- The early phase p1a opens 1.9 to 6.0 ns before p1 in every case (the positive sign that the loop needs).
- The comparator clock `cc` rises 14 to 38 ns after p2 falls, far inside the 488 ns half period.
- The shifters' outputs stay within 0.10 V of the rails (the largest high-side excess is +0.03 V at VDDA 3.63 V).
- The up shifters add 1 to 2.6 ns of skew between each phase and its complement (the complement is the slow side on the turn-off edge of p2), which is what reduces the 50 % gap of p2 to p1a from 3 to 6 ns at the generator (1.8 V table in `layout/clkgen_sc/README.md`) to about 0.1 to 2.7 ns at the switches.

## What this shows and what it does not
Shows: in simulation the phases at the switch gates keep a positive non-overlap in every corner, so no charge path between the vcm, sampling and virtual-ground nodes is closed by the phase timing; the margin is smallest in the fast corner (0.13 ns by the strict criterion).
Does not show: wire resistance and the wiring of the generator inside the hardened macro (the README of `clkgen_sc` notes that wiring added 30 to 38 % to the delays of the earlier custom generator; that scales the delay chains and is expected to increase the gaps, but the macro was not re-extracted); supply bounce and IR drop on VDPWR and VAPWR (ideal supplies here); the clock jitter and the input edge of the chip pin (1 ns); the loop with these edges (the loop runs still use ideal phases, so the effect of an actual 0.1 to 6 ns gap on the SNDR was not simulated; the charge injection is in the transistor-level switch models of the loop runs, which is not the same as the real edges).
