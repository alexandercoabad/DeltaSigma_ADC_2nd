# DeltaSigma_ADC_2nd (skeleton)

2nd-order, 1-bit switched-capacitor delta-sigma ADC with a CIC3 decimator, Sky130, 1.8 V, aimed at a Tiny Tapeout analog tile. Successor to DeltaSigma_ADC_1v8 (1st order, CIC2).

**Status: skeleton.** There is a behavioural study and a verified CIC3 RTL. There is no schematic, no layout and no tile yet. **Target: 12 bit (about 74 dB SNDR), OSR 256, CIC3 with R = 256, 1.024 MHz clock, 2 kHz band (4 kS/s).** The 2.048 MHz / 4 kHz band / 8 kS/s point (same OSR) is a later test. The behavioural model gives about 91 dB at Cs 4 pF, gain 117; extraction is expected to cost 5 to 19 dB (see `docs/DESIGN_TARGETS.md`), so the ideal loop is asked for 85 to 90 dB. A standard-cell inverter OTA (gain 13 to 24) gives only 63 to 73 dB in the model, below target, so the integrator uses the custom 20/20 um OTA of the 1.8 V project. The output code is 16 bit, sent serially (`rtl/cic3_serial.v`).

| What | Where | Works now |
|---|---|---|
| Behavioural loop, sweeps, OTA settling model | `model/`, `model/sweeps/`, results in `model/results/` | `make behav`, `make settle`, `make osr256` |
| CIC3 decimator RTL (R = 256, 25-bit word, 16-bit code, serial output; `OUTW` and `LOG2R` are parameters), testbench and bit-exact Python model | `rtl/`, `tb/`, `model/cic_model.py` | `make cic3` (Icarus Verilog) |
| Cell generators and checks copied from the 1.8 V project | `layout/`, `tile_tools/` | not run here; see `docs/REUSE_MAP.md` |
| CI templates | `ci_templates/` | not active |

Start with `docs/DESIGN_TARGETS.md` (what the model says and what is still open) and `docs/REUSE_MAP.md` (what was copied and what has to change).
