# CIC3 on a 1x1 tile (28 Dec)

Goal: make the pruned CIC3 (docs/CIC3_PRUNED.md) pass the 1x1 GDS flow. The 1x1 run in GDS_logs_7 failed at
detailed placement (DPL-0036) after 129 hold buffers were added.

## Why it failed
Core area is 16,493 um2. Instance area by stage in that run: floorplan 11,905 (72 %), after global placement
12,187, after repair 13,076, after CTS 14,152 (84 %), then 129 hold buffers (+9.5 %) left no room to legalise.
Synthesis area was 11,184 um2 plus 72 clkgen delay cells (about 720 um2, not counted by Yosys).

## What changed
1. `src/cic3q_ser.v` replaces `cic3p_adc_out.v` + `cic3_serial.v`. Same arithmetic (W=25, one shared comb
   subtractor). The 16-bit output shift register is gone: the word is sent straight from the held comb register,
   which is stable from cnt=3 to the next tick. 20 fewer flops (188 to 168). Word at counter 16 to 31, FS at 16.
2. `SYNTH_ADDER_TYPE: "RCA"` in `src/config.json` (ripple-carry full-adder mapping instead of the default Yosys adders).
3. `project.v` now instantiates `cic3q_ser`; `info.yaml` source list and `test/Makefile` updated; tiles "1x1".

## Measured (my Yosys model, same liberty and abc script as your run; it reads 4.3 % low on your baseline, so use ratios)
| Variant | Area um2 | Flops |
|---|---|---|
| baseline (cic3p + cic3_serial, default adders) | 10,701 | 188 |
| baseline, RCA | 9,381 | 188 |
| baseline, FA | 9,326 | 188 |
| cic3q_ser, default adders | 9,668 | 168 |
| **cic3q_ser, RCA (this package)** | **8,178** | 168 |
| cic3q_ser, FA | 8,466 | 168 |

Scaled to your flow this is roughly 8,550 um2 + 720 clkgen = about 9,300 um2 at synthesis, against 11,900 before.
Expected post-CTS utilisation about 70 to 75 % (84 % in the failed run), before hold buffers.

## Verified and not verified
Verified: iverilog testbench `tools/tb_q.v` shows the words of cic3q_ser equal to the old pair (48 words, 0 errors;
random, p=0.875, all ones, all zeros, alternating). Synthesis area as in the table.
NOT verified: placement, CTS, hold repair, routing (no OpenROAD here); your cocotb test.py (tb.v, clkgen_sc_sim.v and
cic_model.py were not in the upload); the gate-level test. The test contract was read from test.py, not run.

## If the 1x1 run still fails, in this order
1. Read the area at each stage in the log. If it is above about 80 % after CTS, go to step 2.
2. Add CTS clustering to config.json (e.g. `"CTS_SINK_CLUSTERING_SIZE": 30`, `"CTS_SINK_CLUSTERING_MAX_DIAMETER": 100`). The failed run used 53 clock buffers (about 1,076 um2) for 188 sinks. Not tried; check the exact key names in your LibreLane version.
3. Lower `PL_RESIZER_HOLD_SLACK_MARGIN` from 0.1 to 0.05. In the failed run the worst real hold slack was +0.009 ns with 0.25 ns uncertainty already applied; the margin alone forced the buffers. Risk: less hold margin in silicon.
4. Raise PL_TARGET_DENSITY_PCT to 75.
5. Last resort: tiles "1x2" (known to pass, run #146).

Not recommended: removing the clkgen delay cells (changes the analog non-overlap time), a 14 or 15 bit output (SNDR ceiling 80 to 86 dB, eats the thin ss/-40 margin), removing datapath resets (about 900 um2 less, but the accumulators then hold X and the GL test fails).
