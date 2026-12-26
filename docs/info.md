<!---
This file is used to generate your project datasheet.
-->

## How it works

A 3rd-order cascaded integrator-comb (CIC) decimator for the 1-bit output of a 2nd-order switched-capacitor delta-sigma modulator
(the digital half of an open-source Sky130 delta-sigma ADC; the analog modulator is a separate design and is not in this tile).

- Input: one bit per clock on `ui[0]` (1 = high).
- Three integrators run at the clock rate, three combs at clock/256 (decimation ratio R = 256, 25-bit modular two's-complement words).
- Output: a 16-bit code (the 25-bit CIC word shifted right by 8, saturated at 65535), updated every 256 clocks and sent serially: on the clock after the update `FS` (`uo[1]`) goes high for one clock while `SDO` (`uo[0]`) carries the MSB, then the next 15 bits follow MSB first, one per clock. `SDO` and `FS` are 0 for the other 240 clocks of the frame.
- R is the localparam `LOG2R` of `src/project.v` (8: R = 256, the default; 9: R = 512, 28-bit words, one word per 512 clocks).
- With the intended 1.024 MHz clock the output rate is 4 kS/s (2 kHz signal band). The design is synchronous, so it also works at any lower clock; at 2.048 MHz the output rate is 8 kS/s for a 4 kHz band.

An all-ones input gives code 65535, all-zeros gives 0, and an alternating 0101... stream gives 32768. The Verilog is bit-exact against the Python model in `test/cic_model.py`.
The first three output codes after reset are the filter filling up and should be ignored.

## How to test

1. Hold `rst_n` low for a few clocks, then release it.
2. Drive a bitstream into `ui[0]`, one bit per clock edge, for example the 1-bit comparator output of a delta-sigma modulator, or a pattern from a microcontroller.
3. Sample `SDO` on every clock (the same clock that drives `clk`); when `FS` is high, that sample is the MSB, and the next 15 samples are the remaining bits. Words arrive every 256 clocks.

The cocotb tests in `test/` check the pin mapping, compare every received word with the model for a 2nd-order delta-sigma bitstream of a sine, check the DC levels, the frame sync and the clock-generator phases.

## External hardware

None for the decimator alone. For a full ADC it needs a delta-sigma modulator driving `ui[0]` from a comparator output, and a receiver that samples `SDO` with the same clock. The tile's pins use the IO supply of the board (3.3 V on the Tiny Tapeout demo board; the specification lists 1.71-5.5 V, inputs are not 5 V tolerant), so a 3.3 V comparator output can drive `ui[0]` directly; check the voltage levels of your own board.

## Clock generator

`src/clkgen_sc.v` is the standard-cell two-phase clock generator of the 1.8 V delta-sigma modulator, built from hard `sky130_fd_sc_hd` instances (86 cells: a cross-coupled NOR core, four `dlygate4sd3_1` chains (8, 8, 8 and 48 cells, 72 delay cells), `inv_4 -> inv_16 -> inv_16` phase drivers). It is generated from `layout/clkgen_sc/clkgen_sc.py` of the modulator repository by `gen_verilog.py`; do not edit it by hand. It is unchanged from the CIC2 version of this macro.
Its clock input is `ui_in[1]`, not `clk`: wire it to the same clock as `clk`. With the generator on `clk`, clock-tree synthesis built clock trees through the generator's cells and failed (GDS run of the CIC2 version). `CLOCK_PERIOD` is 250 ns in `src/config.json` because the generator is timed as a combinational input-to-output path. It adds seven outputs, with these pins: `uio_out[2]` p1a, `uio_out[3]` p1ab, `uio_out[4]` p1, `uio_out[5]` p1b, `uio_out[6]` p2, `uio_out[7]` p2b, `uio_oe[7]` cc. These pins are wired inside the tile, not to pads.
The RTL simulation (`make -C test`) uses `test/clkgen_sc_sim.v`, a behavioural model with the same ports; the gate-level test uses the real cells from the hardened netlist.
The generator was characterised for the 1.024 MHz first-order modulator; its timing at the clock of this decimator has not been re-checked for the 2nd-order loop (see `docs/CIC3_NOTES.md`).

## Analog modulator status (separate design, not in this tile)

The decimator is meant for the 2nd-order switched-capacitor modulator of this repository (`sim/`, `model/`); only transistor-level simulation exists for it, no layout of the analog half yet. State on 26 December 2026:

- At the working point (16x switches, 80 um OTA core, Vref 0.3 V, 50 pF on vcm, real latch, kT/C and reference noise) the loop gives 77 to 82 dB strict SNDR at tt/27, tt/125, tt/-40 and ss/125 with the L 1.0 / W 80 um OTA, one seed each, at half scale (0.15 V input). With the earlier L 0.5 OTA it is 73.7 dB at tt/125, which is the 12-bit line (74 dB), so "12-bit" needs the corner, the amplitude and the seed count stated. ss/-40 has no valid result for the new OTA.
- The limit is a second harmonic: it comes from the static transfer curve of the OTA (gain peaks 0.17 to 0.22 V above vcm and falls below it), not from the switches or settling. See `docs/HD2_FINDING.md`.
- Not modelled: OTA thermal and flicker noise, mismatch, real clocks, layout parasitics. Full-scale input is untested.
