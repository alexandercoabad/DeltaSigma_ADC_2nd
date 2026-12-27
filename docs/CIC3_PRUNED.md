# Pruned, time-shared CIC3 (28 December 2026)

Why: the CIC3 macro of this repository fills a 1x2 tile; the on-tile CIC of tt-vco-adc is a third of that. The reasons are width (25-bit registers), three full-width combs, and two output registers. This version removes what can be removed without changing the transfer function.

## What changed (`rtl/cic3p_adc_out.v`, drop-in for `cic3_adc_out`)
1. **One comb subtractor.** The combs run at fclk/R, so the three subtractions are done in the three clocks after the decimation tick with one subtractor; the three comb delay registers form a ring that rotates once per step. Bit-exact.
2. **Hogenauer pruning** (`tools/hogenauer.py`): for R = 256, N = 3 and the 16-bit code (8 bits dropped at the output) the droppable bits at the input of I1..I3, C1..C3 are 0, 0, 1, 4, 5, 6. I use P3 = 1 (integrator 3) and PC = 4 (all three combs, same width, 21 bits): the integrators keep 25 / 25 / 24 bits. The later comb stages could drop 1 and 2 more bits (B = 5, 6); that was not done, to keep one common width in the shared subtractor.
3. **No dout and no code register.** The comb result register holds the word until the next tick, and the serializer loads `code` while `code_valid` is high. This removes 25 + 16 flip-flops.

Latency: `code_valid` is high at cnt == 3, four clocks after the tick (reference: one clock). It also pulses once, with code 0, right after reset; the first three words are start-up words in both versions. The serial stream is the same, 3 clocks later.

## Verification (`tb/tb_cic3p.v`, `tools/cmp_cic3p.py`, iverilog)
Input streams: random p = 0.5 and 0.9 (40 words), all ones, all zeros (saturation), and 384 words from the 12 saved `dsm2-tmin` modulator records (98,304 bits).
* P3 = PC = 0: **bit-exact**, 0 differences in all words.
* P3 = 1, PC = 4: difference (pruned minus reference) between -1 and +1 LSB of the 16-bit code; rms 0.31 LSB on the modulator records (344 of 381 words identical), 0.23 on random p = 0.5, 0 elsewhere. One 16-bit LSB is 2^-16 of full scale, far below the 12-bit target (74 dB).
Not run: the cocotb test of the tile (`test/test.py`) with the new instance, the 3-clock later serial output is not checked there; gate-level simulation; OpenLane/ORFS hardening.

## Area (`results/cic3p/`, Yosys 0.72 + sky130_fd_sc_hd tt, no placement, one run each)
| version | cells | flip-flops | cell area (um2) | change |
|---|---|---|---|---|
| reference (cic3 + cic3_adc_out + cic3_serial) | 996 | 215 | 10,889 | |
| one comb, full width (bit-exact) | 993 | 205 | 8,886 | -18 % |
| one comb, pruned P3 = 1, PC = 4 | 937 | 188 | 8,258 | **-24 %** |
My reference number is 3 % above the 10,521 um2 of `CIC3_NOTES.md` (different Yosys version and cell set; the flow also placed `lpflow_isobufsrc` cells), so only the ratios mean anything. Without the clock generator (888 um2, not part of this macro here) the saving is the same in absolute terms. 8,258 um2 is about 50 % of a 1x1 core (about 16,500 um2) against 70 % before; with the 60 % target density the macro might close in 1x1, but that needs a real hardening run (buffers, taps, hold fixes add area).

## Not done
* Removing the synchronous resets (the combs cancel initial integrator states; saves a few hundred um2; would leave X in simulation).
* Pruning the serializer.
* Hardening and timing (the clock of 1.024 MHz is slow; `config.json` CLOCK_PERIOD 250 ns is unchanged); Verilator lint (not installed here).

## Switched in the repo (28 December)
`src/project.v` now instantiates `cic3p_adc_out` (P3 = 1, PC = 4); `info.yaml` lists `cic3p_adc_out.v` instead of `cic3.v` and `cic3_adc_out.v`; `test/Makefile` likewise. `rtl/cic3.v`, `rtl/cic3_adc_out.v` and the model checks (`model/run_check3.py`) are unchanged and still test the full-width reference. `test/test.py` compares the words with the full-width model within TOL = 1 LSB (set P3 = PC = 0 in `project.v` and TOL = 0 for the bit-exact version). cocotb RTL test run here (Icarus, cocotb 2.1): 5 of 5 pass.
To go back: restore the `cic3_adc_out` instance in `project.v`, the two names in `info.yaml` and `test/Makefile`, and TOL = 0.
Settings for R = 512 or other code widths: run `tools/hogenauer.py LOG2R OUTW` and set P3 and PC.

## Tile size (28 December): 1x1 failed, 1x2 kept
A 1x1 attempt (`tiles: "1x1"`, `PL_TARGET_DENSITY_PCT` 70) failed in LibreLane: `GPL-0302` (target density 0.70 too low for the free area), then `RSZ-0032` inserted 129 hold buffers for 104 hold-violating endpoints (+9.5 % area), then `DPL-0036` detailed placement failed on 10 instances. My synthesis estimate (about 8,258 + 888 = 9,150 um2, 55 % of a 1x1 core of about 16,500 um2) was too low: the flow adds tap cells, clock buffers and its own mapping, and the real core is probably smaller. `info.yaml` is back to `tiles: "1x2"` and the density to 60. The pruned decimator is kept (verified; lower density at 1x2).
To size 1x1 properly the synthesis area and utilization lines of that log are needed. Possible further savings, not done and probably not enough on their own: no synchronous resets (a few hundred um2), a trimmed serializer; the hold buffers (shift-register paths without logic) add about 10 %.
