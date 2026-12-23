# CIC3 macro (R = 256, serial output): design decisions and what to check after the GDS run

This repository is the CIC2 decimator macro of the 1.8 V first-order ADC converted to the 3rd-order CIC of the 2nd-order modulator project (`DeltaSigma_ADC_2nd`, OSR 256, R = 256, 1.024 MHz, 2 kHz band, 16-bit serial code). The decimator RTL (`src/cic3.v`, `src/cic3_adc_out.v`, `src/cic3_serial.v`) is a copy of `rtl/` of that repository; this repository adds `src/project.v` (top, pins), `info.yaml`, the cocotb tests and the docs. Unchanged from the CIC2 macro: `src/clkgen_sc.v`, the workflows, and `src/config.json` (only one comment).

## Checked here (before any GDS)

* `make -C test` (cocotb 2.1.0, Icarus): 5 of 5 tests pass: pins, 40 words received on SDO against the bit-accurate model for a 2nd-order sine bitstream (a1 = a2 = 0.5, +-1.5 limit), DC levels (65535, 0, 32768), frame sync every 256 clocks, clock phases. A deliberately wrong first serial bit and a swapped SDO/FS pin order were both caught. The decimation ratio is one switch: `localparam LOG2R` in `src/project.v` (8: R = 256, 9: R = 512) and `LOG2R=9 make -C test` for the tests; both settings pass 5 of 5.
* Verilator lint (`-Wall`, cell stubs for the 6 sky130 cell types of the clock generator): no warnings (the file-name/module-name style warning switched off).
* Yosys synthesis of the top to sky130_fd_sc_hd (tt liberty, low-power-flow cells excluded, no timing constraints, no placement): R = 256: 1094 cells, 215 flip-flops, about 11,410 um2 of cell area, of which the clock generator is 888 um2 (86 cells) and decimator plus serializer 10,521 um2. R = 512 with the same serial output: 1172 cells, 234 flip-flops, 12,249 um2.

## Not done here

* The GDS itself: it is built by the `gds` workflow (LibreLane) after a push; nothing of the flow ran in this repository.
* Gate-level test, timing/hold results, and any extraction.
* Clock-generator timing for the 2nd-order loop: its edges (dead times about 3 ns, comparator clock about 20 ns after the early phase) were characterised for the first-order modulator at 1.024 MHz.

## Decisions

* **Serial pin assignment** (open item 4 of the ADC repository): `uo[0]` = SDO, `uo[1]` = FS, `uo[7:2]` = 0. No bit clock is output: the receiver samples SDO with the same clock that drives `clk` (one bit per clock). A `code_valid` pin was left out; FS marks the word start. If you want it, it is one more `uo` pin (`cic3_adc_out` already has the signal). `uio[1:0]` are now unused inputs: in the analog tile `uio_out[1:0]`, `uio_oe[1:0]` and `ui_in[2]` no longer need to be wired, and only `uo_out[1:0]` carry data (the other `uo_out` bits are constant 0).
* **Macro hardened as 1x2; target analog tile 2x2.** `info.yaml` says `tiles: "1x2"` because this repository hardens the digital macro: 11,410 um2 (R = 256, serial) is about 70 % of a 1x1 core (about 16,500 um2) before the flow adds buffers, taps and hold fixes, too dense for `PL_TARGET_DENSITY_PCT` 60 (the CIC2 macro closed at 45 % in 1x1). A 1x1 attempt would need a target density near 80 or a smaller design. The macro then goes into the 2x2 analog tile (next section); its empty rows can be cropped afterwards, as was done for the CIC2 macro. OSR 256 does not shrink the decimator much: 11,410 um2 against 12,343 um2 for R = 512 with the byte-select output of the first version of this macro, because the 3 bits less in each of the 6 registers are offset by the 16-bit shift register and counter of the serializer.
* **Output code 16 bit** as decided in `DeltaSigma_ADC_2nd/docs/DESIGN_TARGETS.md`; `OUTW` is a parameter of `cic3_adc_out` and `cic3_serial` (`src/project.v` sets 16 in both places).
* **Module name** `tt_um_cic3_decimator`. Inside the analog tile it need not be unique; for a stand-alone shuttle entry rename it (and `test/tb.v`).

## Tile budget and OSR choice (target: 2x2 analog tile)

Target: the 2x2 analog tile, 319.24 x 225.76 um = 72,073 um2 (tile definition of the 1.8 V project; that 2x2 is the largest analog size of the shuttle is the author's statement and was not checked here). Everything below is an estimate, not a layout result.

| Item | Estimate | Basis |
|---|---|---|
| Decimator macro as hardened in a 1x2 digital tile | 161 x 225.76 = 36,350 um2, 50 % of the tile (full height, half the width), so the analog part gets about 158 x 226 = 35,700 um2. Less if the empty rows are cropped. | tile definition; CIC2 macro crop |
| Capacitors, 18 to 20 pF at Cs 4 pF (Ci1 about 11 pF, second integrator TBD) | 13,000 to 15,000 um2 | `DESIGN_TARGETS_OSR512_old.md` of the ADC repository, at the 1.8 V project's array density |
| Two OTAs (938 um2 each in the 1.8 V tile), comparator (about 2,800 um2 including its margin), vcm replica (about 530 um2), about 12 transmission gates | about 6,000 um2 | block extents of `layout/tile1x2/topdef.py` of the 1.8 V project; the second OTA and the extra switches are an assumption |

The analog half then needs about 20,000 of 35,700 um2, roughly 56 % before routing channels and margins (the 1.8 V 1x2 tile had 42 % in its analog region). The 2x2 tile has room.

**R = 256 against R = 512 changes this very little.** Same synthesis, same serial output: R = 256 is 11,410 um2 (1094 cells, 215 flip-flops), R = 512 is 12,249 um2 (1172 cells, 234 flip-flops): +839 um2 (+7 %), about 1.2 % of the tile, and no difference at all while the macro keeps its 1x2 die. The choice is therefore not an area question:

* Behavioural model (ADC repository, Cs 2 to 8 pF): OSR 128 gives 83 dB, **OSR 256 gives 90 to 93 dB, OSR 512 gives 94 to 99 dB**, so 512 buys about 4 to 6 dB.
* The cost of 512 is either half the band (1 kHz at the 1.024 MHz clock, 2 kS/s) or a doubled clock (2.048 MHz for the same 2 kHz band as OSR 256). The 1.8 V first-order schematic lost tones above 1.5 MHz, so a higher clock is a real risk for a gain of a few dB.
* Margin: 91.5 dB (OSR 256, Cs 4 pF, OTA gain 117) minus the 5 to 19 dB that the first-order project lost to extraction leaves 72 to 86 dB against the 74 dB target, so the worst case misses by about 2 dB. The cheap model margin left is Cs 8 pF (93.1 against 91.5 dB at 4 pF) or a differential loop (about 1.6 to 2 dB at the same Cs). The extraction loss itself has to be measured early, on the schematic-level loop with the real cells.

**Decision: R = 256 at 1.024 MHz (2 kHz band, 4 kS/s) as primary.** Reasons: clock rate and band, not area. R = 512 stays a one-line change: `localparam LOG2R = 9` in `src/project.v` and `LOG2R=9` for the tests (both pass); the Python model takes `log2r`. If the extracted loop turns out to be short of 74 dB, moving to R = 512 at the same 1.024 MHz clock (1 kHz band) is the first fallback, and it costs no tile area.

## Where the area could still come from

* Hogenauer register pruning (not done; it needs a pruned model and tests): for N = 3, R = 256, 25-bit registers and a 16-bit output the standard formula lets the stage registers drop 0, 0, 2, 5, 6 and 7 bits (integrators 1 to 3, combs 1 to 3), which is 20 of the 150 stage-register bits (13 %), so roughly 5 to 8 % of the decimator area.
* `OUTW` = 12 removes 4 bits of output register and shift register and lets pruning go further, but a 12-bit code limits the converter to about 68 to 74 dB (see `DESIGN_TARGETS.md`).
* The remaining area is mostly the 6 x 25-bit registers and 3 + 3 adders at 1.024 MHz; a serial or bit-slice arithmetic style would trade area for clock rate, which this design does not have (the clock is 1.024 MHz, far below what the cells can do), but it is a redesign, not a parameter.

## After the GDS run, check

* the netlist still holds the 86 clock-generator cells (the 72 delay cells are buffers that timing repair may remove or resize) and the 215 flip-flops; no extra buffers on the phase nets;
* setup and hold slack at the 250 ns clock; core utilization;
* then extract the clock-generator edge timing again (`hardened_clk.py` of the ADC repository's `tile_tools/pex/` builds the hardened clock-generator netlist from `tt_um_cic3_decimator.nl.v`).

## Run the tests locally

    pip install -r test/requirements.txt
    make -C test            # RTL; needs Icarus Verilog
