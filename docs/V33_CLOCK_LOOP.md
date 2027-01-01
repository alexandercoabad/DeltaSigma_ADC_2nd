# 3.3 V loop with the simulated clock edges (workflow dsm2-v33k)

Question: does the loop still reach its SNDR when the six switch phases are the waveforms of the real clock path (1.8 V generator, four up shifters, 20 switch gates as load, wire C from the extraction) instead of ideal pulses?

Ideal phases in the loop have 49 ns gaps (p1 ends at 0.47 T, p2 starts at 0.52 T). The simulated path has 0.13 to 4 ns gaps (`V33_CLOCK_PHASES.md`), so this is the harsher case.

Method. `tools/clk_pwl.py` cuts one steady-state clock period out of the `tb_clk33.py` waveform of a corner (ss/-40 at 2.97 V and 1.62 V, tt/27 and tt/125 at 3.3 V and 1.8 V) and writes `sim/clk33/pwl_<corner>.csv` (about 1200 points, 5 mV steps, window starting 0.02 T before the p1a rise so that the generator's own p1a, p1, p2 timing is kept). `sim/run_dsm2_fd_clk.py` replaces the six ideal phase sources of the loop by that table, repeated every period (PWL r=0; points closer than 0.1 ns are dropped, because closer points made ngspice stop with "timestep too small" after 9 clocks), and then runs `run_dsm2_fd_pex.py` unchanged (extracted C on).

Check done locally: one 64-point run at tt/27 completes, 116 s against 57 s for the ideal-phase control, same supply current (1344 against 1340 uA) and similar swings (out2 1.48 to 1.99 V against 1.34 to 1.86 V). That is a smoke test, not a result.

Workflow `dsm2-v33k`: 3 corners x seeds 1, 2 = 6 jobs, same settings as `dsm2-v33p`. Control: the p1 runs of `dsm2-v33p` (same corner, same seed); do not rerun them. Read the output SNDR after the CIC3 against them; only a shift larger than the seed spread (1.6 to 2.7 dB) counts. Jobs take about twice as long as the v33p jobs; the 345 min limit is kept.

Not covered: the latch phase `pl` is still ideal (the comparator clock of the layout is unverified), wire resistance, supply bounce, the sf and fs corners (their waveforms exist in `sweep.jsonl` but are not used).
