# 3.3 V loop with the simulated clock edges (workflow dsm2-v33k)

Question: does the loop still reach its SNDR when the six switch phases are the waveforms of the real clock path (1.8 V generator, four up shifters, 20 switch gates as load, wire C from the extraction) instead of ideal pulses?

Ideal phases in the loop have 49 ns gaps (p1 ends at 0.47 T, p2 starts at 0.52 T). The simulated path has 0.13 to 4 ns gaps (`V33_CLOCK_PHASES.md`), so this is the harsher case.

Method. `tools/clk_pwl.py` cuts one steady-state clock period out of the `tb_clk33.py` waveform of a corner (ss/-40 at 2.97 V and 1.62 V, tt/27 and tt/125 at 3.3 V and 1.8 V) and writes `sim/clk33/pwl_<corner>.csv`. `sim/run_dsm2_fd_clk.py` fits each of the six phases with a trapezoid (PULSE source): the two edges are placed at the simulated 50 % crossing times and get the simulated 10 to 90 % transition times (scaled to 0 to 100 %), levels 0 and VDD. The non-overlap gaps and the skews of the generator are kept; the overshoot of a few tens of mV and the exact edge shape are not. It then runs `run_dsm2_fd_pex.py` unchanged (extracted C on). The fitted edges are printed in the job log (`[clk]` lines).

First attempt (2 Jan, `dsm2-v33k` as first sent): the whole period as a PWL table repeated with `r=0`. All six jobs aborted with ngspice "timestep too small" after 9 to 1000 clocks (every retry, 12 attempts each), so that result says nothing about the loop; the table approach was dropped.

Checks done locally with the trapezoid version (seed 1, N = 256, 386 clocks, first attempt, no abort): tt/27 completes with 1342 uA supply current (1340 uA with ideal phases) and out2 1.46 to 1.97 V; ss/-40 completes with 634 uA and out2 1.13 to 1.58 V. tt/125 was not run (its edge fit works). A 64-point run takes 78 s against 57 s for the ideal-phase control, so an 8192-point job should take about 1 h, against about 40 min. These are smoke tests with too few points for an SNDR.

## Result of dsm2-v33k (trapezoid edges), 2 Jan
Of the six jobs, two completed and four aborted (12 failed attempts each: ss/-40 seed 1, tt/27 seeds 1 and 2, tt/125 seed 2). Completed, in-band SNDR of the run against the ideal-phase runs of the same seed (extracted C, control = without extracted C):

| run | real edges (v33k) | ideal phases, extracted C | control | attempts |
|---|---|---|---|---|
| tt/125 seed 1 | 82.2 dB | 81.9 | 81.2 | 1 |
| ss/-40 seed 2 | 81.9 dB | 84.8 | 83.3 | 11 |

The tt/125 run shows no shift; the ss/-40 run is 2.9 dB below the ideal-phase run and 1.4 dB below the control, at the edge of the seed spread (1.6 to 2.7 dB), and it needed 11 solver attempts, so its trajectory is not comparable. Two runs out of six do not decide whether the clock edges cost anything; the like-for-like set is `dsm2-v33k1`.

Cause of the aborts. ngspice stops with "Timestep too small ... trouble with node bvinn#branch" (or bvrn) at the p1a/p1ab edge. The behavioural pin sources `Bvinp`, `Bvinn`, `Bvrp`, `Bvrn` are written `V = v(vcm) + ...`, so they follow the on-chip vcm node with zero delay, and vcm is tied to the switch network: a zero-delay loop vcm -> source -> switch -> capacitor -> switch -> vcm whose loop gain tends to 1 when the step shrinks (analysis in the aborts zip, checked against the netlist; the same structure is in the passing ideal-phase runs, which have slower edges). Lagging only the two vin sources did not help. Setting trtol=20 or gmin=1e-10 passed the failing points, but any option change changes the trajectory, so that is not a fix. With `vcm_lag_us=2` (the four sources follow a 2 us low-pass of vcm, ideal source + 1 kohm + 2 nF) both failing tt/27 cases passed their former failure points (18.6 us for seed 2; 665 us for seed 1, run to 700 us). A full run with the lag has not been completed locally.

The lag changes the physics slightly: the pins no longer react to the chip's own vcm within a clock (as with external pins); the DC common mode is the same. Therefore the v33k runs and the v33p controls are not strictly comparable with it on, and `dsm2-v33k1` (12 jobs: K = real edges, C = ideal phases, both with `vcm_lag_us=2`) gives a like-for-like pair per corner and seed. `run_dsm2_fd_clk.py` now runs without `clk=` (ideal phases) for the C jobs.

## Workflow dsm2-v33k1
3 corners x seeds 1, 2 x {K, C} = 12 jobs, same settings as `dsm2-v33p` plus `vcm_lag_us=2`. K uses the simulated clock edges (`clk=sim/clk33/pwl_<corner>.csv`), C the ideal phases. Read the output SNDR after the CIC3 and the in-band SNDR of K against C of the same corner and seed; only a shift larger than the seed spread (1.6 to 2.7 dB) counts. C against the `dsm2-v33p` p1 runs shows the effect of the lag alone. A job takes about 1 h. If a job still aborts, the log shows the failing node and clock.

Not covered: the latch phase `pl` is still ideal (the comparator clock of the layout is unverified), wire resistance, supply bounce, the sf and fs corners (their waveforms exist in `sweep.jsonl` but are not used).
