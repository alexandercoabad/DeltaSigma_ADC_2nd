# DeltaSigma_ADC_2nd (skeleton)

2nd-order, 1-bit switched-capacitor delta-sigma ADC with a CIC3 decimator, Sky130, 1.8 V, aimed at a Tiny Tapeout analog tile. Successor to DeltaSigma_ADC_1v8 (1st order, CIC2).

**Status: skeleton.** There is a behavioural study and a verified CIC3 RTL. There is no schematic, no layout and no tile yet. Target: about 90 dB SNDR in a 4 kHz band; the behavioural model gives about 95 dB, and extraction is expected to cost several dB (see `docs/DESIGN_TARGETS.md`).

| What | Where | Works now |
|---|---|---|
| Behavioural loop, sweeps, OTA settling model | `model/`, `model/sweeps/`, results in `model/results/` | `make behav`, `make settle` |
| CIC3 decimator RTL (R = 512, 28-bit), testbench and bit-exact Python model | `rtl/`, `tb/`, `model/cic_model.py` | `make cic3` (Icarus Verilog) |
| Cell generators and checks copied from the 1.8 V project | `layout/`, `tile_tools/` | not run here; see `docs/REUSE_MAP.md` |
| CI templates | `ci_templates/` | not active |

Start with `docs/DESIGN_TARGETS.md` (what the model says and what is still open) and `docs/REUSE_MAP.md` (what was copied and what has to change).
