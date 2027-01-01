# 3.3 V loop with the simulated clock edges (workflow dsm2-v33k)

Question: does the loop still reach its SNDR when the six switch phases are the waveforms of the real clock path (1.8 V generator, four up shifters, 20 switch gates as load, wire C from the extraction) instead of ideal pulses?

Ideal phases in the loop have 49 ns gaps (p1 ends at 0.47 T, p2 starts at 0.52 T). The simulated path has 0.13 to 4 ns gaps (`V33_CLOCK_PHASES.md`), so this is the harsher case.

Method. `tools/clk_pwl.py` cuts one steady-state clock period out of the `tb_clk33.py` waveform of a corner (ss/-40 at 2.97 V and 1.62 V, tt/27 and tt/125 at 3.3 V and 1.8 V) and writes `sim/clk33/pwl_<corner>.csv`. `sim/run_dsm2_fd_clk.py` fits each of the six phases with a trapezoid (PULSE source): the two edges are placed at the simulated 50 % crossing times and get the simulated 10 to 90 % transition times (scaled to 0 to 100 %), levels 0 and VDD. The non-overlap gaps and the skews of the generator are kept; the overshoot of a few tens of mV and the exact edge shape are not. It then runs `run_dsm2_fd_pex.py` unchanged (extracted C on). The fitted edges are printed in the job log (`[clk]` lines).

First attempt (2 Jan, `dsm2-v33k` as first sent): the whole period as a PWL table repeated with `r=0`. All six jobs aborted with ngspice "timestep too small" after 9 to 1000 clocks (every retry, 12 attempts each), so that result says nothing about the loop; the table approach was dropped.

Checks done locally with the trapezoid version (seed 1, N = 256, 386 clocks, first attempt, no abort): tt/27 completes with 1342 uA supply current (1340 uA with ideal phases) and out2 1.46 to 1.97 V; ss/-40 completes with 634 uA and out2 1.13 to 1.58 V. tt/125 was not run (its edge fit works). A 64-point run takes 78 s against 57 s for the ideal-phase control, so an 8192-point job should take about 1 h, against about 40 min. These are smoke tests with too few points for an SNDR.

Workflow `dsm2-v33k`: 3 corners x seeds 1, 2 = 6 jobs, same settings as `dsm2-v33p`. Control: the p1 runs of `dsm2-v33p` (same corner, same seed); do not rerun them. Read the output SNDR after the CIC3 against them; only a shift larger than the seed spread (1.6 to 2.7 dB) counts. Jobs take about 1.4 times as long as the v33p jobs; the 345 min limit is kept.

Not covered: the latch phase `pl` is still ideal (the comparator clock of the layout is unverified), wire resistance, supply bounce, the sf and fs corners (their waveforms exist in `sweep.jsonl` but are not used).
