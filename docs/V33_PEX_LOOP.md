# 3.3 V loop with layout parasitics (31 Dec 2026)

**Status: run complete (18 of 18 jobs). Extracted capacitance does not change the SNDR beyond seed noise; see Result.**

## What is simulated
The final 3.3 V loop (caps set E, vcm 10 pF, 0.25 V per side, bin 5, N = 8192, `real_latch=1`, CMFB inverter + 1 MOhm) at **OTA_SCALE 0.5**, the OTA that is laid out (the earlier set-E runs used 0.25). Three modes of `sim/run_dsm2_fd_pex.py`:

| mode | meaning |
|---|---|
| `pex=0` | control, nothing added |
| `pex=1` | all Magic-extracted tile capacitances added |
| `pex=2` | as 1, minus the MIM-associated g-out and t-b pairs (they may double count the `cap_mim` devices) |

18 jobs: ss/-40 C 2.97 V, tt/27 C 3.3 V, tt/125 C 3.3 V; seeds 1 and 2; modes 0, 1, 2. Compare mode 1 and 2 with mode 0 of the same corner and seed. The loop is chaotic (solver settings moved earlier results by 3 to 12 dB), so a shift counts only if it is larger than the seed-to-seed spread of the controls.

## Where the capacitances come from
`tools/pex_label.py` puts a `NET_<name>` label on every pin of the tile GDS, `tools/ext_pex.tcl` runs a flat Magic extraction (`cthresh 0`, `rthresh infinite`), `tools/pex_parasitics.py` writes `sim/pex/pex1_nets.csv` (per-net C to ground/supply and to unlabelled nodes) and `pex1_pairs.csv` (net-to-net coupling, 427 pairs). `run_dsm2_fd_pex.py` maps them onto the nodes of the loop netlist: ground caps on free nodes (23 nodes, 808 fF), floating caps between two free nodes (72 pairs >= 0.2 fF, 830 fF). A coupling to an ideal source (clock phases, vin, vref) or to a net the sim does not have (clock buffers, `qd`, `cc`, `ena`) becomes a ground cap on the other node.

Largest items: g1-out1 157 fF (6.3 % of Ci1), g2-out2 70 fF (7 % of Ci2), t-b 51 to 62 fF (about 6 % of Cs1), 30 fF (6 % of Cs2). They look like one roughly uniform 6 % MIM-associated extra, so they mostly scale the loop gains and leave the ratios alone; mode 2 shows how much the result depends on them. Clock couplings to the analog nodes are at most about 4 fF each; vcm couples 10 fF to p1ab and 7 fF to q (it holds 10 pF).

## Not covered
Wire resistance; parasitics inside the OTA, TG and latch cells beyond what the extraction puts on these nets; the layout comparator `comp_compact` (the sim keeps its own `real_latch` latch, a different topology whose polarity and timing against the sim phase are unverified); clock-generator timing; the supply IR drop (see `V33_POWER_CHECK.md`, at most about 64 mV worst case).

## Result (31 Dec 2026, run dsm2-v33p, 18 of 18 jobs complete, none aborted)

Output SNDR after the CIC3 (median of 16 phases, dB) and in-band strict SNDR from the bit stream; mean of seeds 1 and 2. Full table: `docs/V33_PEX_LOOP_summary.md`.

| corner | output p0 / p1 / p2 | in-band p0 / p1 / p2 | seed-to-seed spread of p0 output |
|---|---|---|---|
| ss/-40 C 2.97 V | 88.9 / 87.5 / 87.7 | 84.7 / 84.5 / 85.8 | 1.6 dB |
| tt/27 C 3.3 V | 87.2 / 86.9 / 86.9 | 83.0 / 83.5 / 82.3 | 2.7 dB |
| tt/125 C 3.3 V | 86.1 / 86.5 / 86.4 | 80.7 / 81.5 / 81.7 | 2.3 dB |

- The extracted capacitance (p1) and the variant without the MIM-associated pairs (p2) change the output SNDR by -2.0 to +0.6 dB against the control of the same corner and seed (mean -0.5 dB for p1, -0.4 dB for p2), and the in-band figure by -1.8 to +1.5 dB. The control's own seed-to-seed spread is 1.6 to 2.7 dB, so no change is distinguishable from seed noise: **no measurable degradation, and none can be claimed as an improvement either.**
- Lowest values over the 18 jobs: output 84.9 (p0), 85.5 (p1), 85.2 (p2) dB; in-band 80.4, 81.2, 81.1 dB. All are above the 74 dB (12-bit) target by at least 6 dB in band and 11 dB at the output.
- p1 against p2 shows the MIM-associated 6 % extra does not matter either.
- Supply current is unchanged (634 uA ss/-40, 1340 uA tt/27, 1285 uA tt/125), swing 0.90 to 0.98 Vref at stage 2.
- Two seeds per cell, one run each: a shift below about 2 dB would need more seeds. HD2 stays between -87 and -102 dBc in every job.

What this does not show: wire resistance, the internals of the OTA, switch and latch cells, clock-generator timing and the layout comparator are still not in the model, so this is a capacitance-only check of the 3.3 V loop.

## Layout comparator against the simulated latch (31 Dec 2026)
The comparator in the tile (`comp_compact`, extracted with wiring capacitance, no wire resistance) was already run on the 3.3 V test bench (`analog/tb_comp_pex.py`, results in `results/analog/comp_postlayout.jsonl`): clock high = evaluate (clock pulse from 0.10 T, 0.40 T wide), q high when inp > inn, one transition on a 0.5 mV ramp up and down (no hysteresis), offset -0.75 to -1.25 mV over ss/ff/sf/fs at 27 C and at ss 125 C 3.0 V and ff -40 C 3.6 V, decision delay 2.1 to 4.1 ns after the clock edge (the simulated latch window `pl` is 0.10 to 0.20 T, about 98 ns), q and qb complementary. The simulated latch in the loop (`real_latch=1`) has the same polarity and evaluate phase and no offset (`lat_vos` 0). So the two agree in function; the differences are the 1 mV offset (shaped by two integrators in a 2nd-order loop, expected to be negligible, not simulated here) and the topology. Not checked: that the clock `cc` delivered by the clock generator to the comparator has the `pl` phase (that is the clock-generator timing item above).

## Smoke test (local, 300 cycles, tt/27 C, OTA_SCALE 0.5, seed 1)
Both modes ran to the end (430 of 430 clocks, first solver attempt, about 12 min each; a full 8192-point run is about 4 h). The extra C moved the stage-2 differential swing from 0.66 to 0.78 of Vref; the supply current did not change (1340 uA). 300 cycles are too few for an SNDR, so this only shows that the netlist, the added caps and the solver work. No SNDR claim yet.

## Run (done)
Add the files, then Actions -> `dsm2-v33p` -> Run workflow. The summary reports in-band strict SNDR, output SNDR after the CIC3, HD2/HD3, swing and power for every job.

## Figures and the INL run (31 Dec 2026)
`paper/make_figs_v33p.py RAW_V33P RAW_V33I OUTDIR` draws `fig_tile_sine` (bit stream over one input period with the input, CIC3 output codes as stems with a sine fit) and `fig_tile_inl` (spectra with and without the extracted C, the 18 runs, and, once `dsm2-v33i` has run, the INL of 17 DC levels and SNDR against level). Workflow `dsm2-v33i` (55 jobs): 17 DC levels from -0.28 to +0.28 V per side at ss/-40, tt/27 and tt/125 (2560 clocks each; code = mean of the CIC3 output after 4 settling samples; INL against the least-squares line in 12-bit LSB) and four sine levels (-1.6, -6, -20, -40 dBFS) at tt/27. `run_dsm2_fd_pex.py dc=1` removes the sine from the input sources. The INL is one run per point, so it contains the loop's run-to-run noise; read it as an upper bound of the static error. 

## Result of dsm2-v33i (1 Jan 2027, 55 of 55 jobs complete, none aborted)

INL (12-bit LSB, against the least-squares line of 17 DC inputs from -0.28 to +0.28 V per side, one run per point, extracted capacitances, OTA_SCALE 0.5):

| corner | max INL | rms INL | gain (code/2^16 per V per side) | gain error against 1.667 |
|---|---|---|---|---|
| ss/-40 C 2.97 V | 0.12 | 0.06 | 1.651 | -0.9 % |
| tt/27 C 3.3 V | 0.19 | 0.09 | 1.641 | -1.5 % |
| tt/125 C 3.3 V | 0.34 | 0.16 | 1.638 | -1.7 % |

The INL is a smooth S-shape; the code scatter among the six averaged outputs of a level is at most one 16-bit code. The ideal gain 1/(0.6 V) assumes Vref = 0.3 V per side. This is a DC test: it does not show noise or dynamic nonlinearity.

SNDR against level (tt/27, extracted C, strict in band): 83.9 dB at -1.6 dBFS (0.25 V per side), 83.6 at -6, 70.5 at -20, 49.6 at -40. Slope about 1 below -6 dBFS, flat above; extrapolating -40 dBFS to 0 dB gives a dynamic range of about 90 dB in the 2 kHz band.
