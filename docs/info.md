<!---
This file is used to generate your project datasheet.
-->

## How it works

A fully differential **second-order switched-capacitor delta-sigma ADC** (Sky130, 3.3 V thick-oxide `g5v0d10v5` devices, OSR 256, 1.024 MHz clock, 2 kHz band, aimed at 12 bits) with an on-chip **3rd-order CIC decimator** (R = 256) that sends a 16-bit code serially. The layout is hand made (Magic) and placed and routed with an own grid router in a 2x2 analog tile with VAPWR (319.24 x 225.76 um): four OTAs on a self-biased inverter, 20 sampling switches, two capacitor arrays, four CMFB half cells, a 2 pF vcm MOS capacitor, a common-mode replica, a StrongARM comparator, level shifters (3.3 V to 1.8 V for the comparator output, four 1.8 V to 3.3 V for the clock phases) and the decimator macro with its clock generator. The tile status is under "Tile status" below. **All performance numbers on this page are from schematic-level simulation; nothing has been measured on silicon.**

### Pins of the tile
| pin | function |
|---|---|
| `ua[0]` | `vinp`: positive analog input, centred on the on-chip common mode (about 1.65 V) |
| `ua[1]` | `vinn`: negative analog input |
| `ua[2]` | `vrp`: positive reference (the simulations use Vref = 0.3 V, so about the common mode + 0.3 V) |
| `ua[3]` | `vrn`: negative reference (about the common mode - 0.3 V) |
| `clk` | 1.024 MHz clock of the decimator |
| `ui_in[1]` | `CLKGEN_IN`: input of the on-chip two-phase clock generator, the same 1.024 MHz clock as `clk` (wire both to the same source) |
| `rst_n`, `ena` | reset (low = reset) and enable of the decimator |
| `uo_out[0]` | `SDO`: 16-bit code, MSB first, one bit per clock |
| `uo_out[1]` | `FS`: frame sync, high during the MSB |
| `VAPWR` / `VDPWR` / `VGND` | 3.3 V analog supply / 1.8 V digital supply (decimator and clock generator) / ground |

The common mode (about 1.65 V) is made on the chip by a replica of the OTA and is not available on a pin. `ua[4]`, `ua[5]` are not connected. `ui_in[0]` is not used (the comparator output reaches the decimator inside the tile). The other unused outputs (`uo_out[2..7]`, `uio_out[0..7]`, `uio_oe[0..7]`) are tied to VGND.

### The decimator

- Input: one bit per clock on `ui[0]` (1 = high).
- Three integrators run at the clock rate, one shared comb subtractor is used three times per output word in a ring of delay registers (decimation ratio R = 256, 25-bit modular two's-complement arithmetic). The word widths are pruned (Hogenauer): integrator 3 is 24 bits and the combs 21 bits, which saves 24 % of the flip-flops against the full-width filter (`docs/CIC3_PRUNED.md`).
- Output: a 16-bit code, updated every 256 clocks and sent serially straight from the comb register (`src/cic3q_ser.v`, no separate shift register): at counter values 16 to 31 of each frame `FS` (`uo[1]`) is high for one clock while `SDO` (`uo[0]`) carries the MSB, then the next 15 bits follow MSB first, one per clock. `SDO` and `FS` are 0 for the other clocks of the frame.
- R is the localparam `LOG2R` of `src/project.v` (8: R = 256, the default; 9: R = 512, 28-bit words, one word per 512 clocks).
- With the intended 1.024 MHz clock the output rate is 4 kS/s (2 kHz signal band). The design is synchronous, so it also works at any lower clock; at 2.048 MHz the output rate is 8 kS/s for a 4 kHz band.

An all-ones input gives code 65535, all-zeros gives 0, and an alternating 0101... stream gives 32768. Because of the pruning the Verilog is within 1 LSB of the 16-bit code of the full-width Python model in `test/cic_model.py` (the cocotb test uses `TOL = 1`; on modulator records 344 of 381 words are identical and the rms difference is 0.31 LSB; with `P3 = PC = 0` it is bit-exact). On 12 modulator records the output SNDR differs by at most 0.5 dB from the full-width filter. As a stand-alone macro: 1x1, hardened with SYNTH_ADDER_TYPE RCA and density 70 (GDS run 152: 60.9 % utilisation, 168 flip-flops, precheck 19 of 19, gate-level test 5 of 5; `docs/CIC3_1X1.md`).
The first three output codes after reset are the filter filling up and should be ignored.

## How to test

**Whole tile (not yet tried; no silicon):**
1. Supply VAPWR 3.3 V (analog, simulated at 2.97 to 3.63 V), VDPWR 1.8 V and ground.
2. Put the same 1.024 MHz clock (1.8 V swing, as the decimator macro is on the 1.8 V rail) on `clk` and `ui_in[1]`.
3. Hold `rst_n` low for a few clocks, then release it, with `ena` high.
4. Apply a differential input on `ua[0]`, `ua[1]` around about 1.65 V (the simulations use up to 0.25 V per side) and the references on `ua[2]`, `ua[3]`. The input and reference pins go through the pad path of the tile (below 500 ohm, 5 pF); the input source resistance has not been studied for this loop.
5. Sample `SDO` and `FS` as in step 3 of the decimator test below. The first three output codes after reset are the filter filling up.

**Decimator alone (RTL / macro test, drives the bit input directly):**
1. Hold `rst_n` low for a few clocks, then release it.
2. Drive a bitstream into `ui[0]`, one bit per clock edge, for example the 1-bit comparator output of a delta-sigma modulator, or a pattern from a microcontroller. (In the full tile `ui_in[0]` is not a pin you drive: the comparator output goes to the macro inside the tile.)
3. Sample `SDO` on every clock (the same clock that drives `clk`); when `FS` is high, that sample is the MSB, and the next 15 samples are the remaining bits. Words arrive every 256 clocks.

The cocotb tests in `test/` check the pin mapping, compare every received word with the model for a 2nd-order delta-sigma bitstream of a sine, check the DC levels, the frame sync and the clock-generator phases.

## External hardware

For the tile: a 3.3 V supply, a 1.8 V supply, a 1.024 MHz clock, a differential analog source with a common mode of about 1.65 V, two reference voltages, and a receiver that samples `SDO` and `FS` with the same clock. For the decimator alone (RTL): a bitstream on `ui[0]` and a receiver for `SDO`. The tile's pins use the IO supply of the board (3.3 V on the Tiny Tapeout demo board; the specification lists 1.71-5.5 V, inputs are not 5 V tolerant), so a 3.3 V comparator output can drive `ui[0]` directly; check the voltage levels of your own board.

## Clock generator

`src/clkgen_sc.v` is the standard-cell two-phase clock generator of the 1.8 V delta-sigma modulator, built from hard `sky130_fd_sc_hd` instances (86 cells: a cross-coupled NOR core, four `dlygate4sd3_1` chains (8, 8, 8 and 48 cells, 72 delay cells), `inv_4 -> inv_16 -> inv_16` phase drivers). It is generated from `layout/clkgen_sc/clkgen_sc.py` of the modulator repository by `gen_verilog.py`; do not edit it by hand. It is unchanged from the CIC2 version of this macro.
Its clock input is `ui_in[1]`, not `clk`: wire it to the same clock as `clk`. With the generator on `clk`, clock-tree synthesis built clock trees through the generator's cells and failed (GDS run of the CIC2 version). `CLOCK_PERIOD` is 250 ns in `src/config.json` because the generator is timed as a combinational input-to-output path. It adds seven outputs, with these pins: `uio_out[2]` p1a, `uio_out[3]` p1ab, `uio_out[4]` p1, `uio_out[5]` p1b, `uio_out[6]` p2, `uio_out[7]` p2b, `uio_oe[7]` cc. These pins are wired inside the tile, not to pads.
The RTL simulation (`make -C test`) uses `test/clkgen_sc_sim.v`, a behavioural model with the same ports; the gate-level test uses the real cells from the hardened netlist.
The generator was characterised for the 1.024 MHz first-order modulator; its timing at the clock of this decimator has not been re-checked for the 2nd-order loop (see `docs/CIC3_NOTES.md`).

## Tile status (30 December 2026)

- **Tiny Tapeout precheck: 19 of 19 on the submitted GDS** (`gds` run #216, commit a1c96f3; `ci` run #215, reproduce and container jobs, green). The tile without the ties of the unused outputs passed in run #202 (commit 0b3b684) after two failed attempts at the nwell-to-urpm check (`docs/PRECHECK_NWELL_URPM.md`).
- Top cell `tt_um_alexandercoabad_dsm2_adc`, `info.yaml`: `tiles: 2x2`, `analog_pins: 4`, `uses_vapwr: true`, workflow `custom_gds`. 39 blocks placed (47,763 um2 = 66.3 % of the die, no overlaps), 48 nets routed on met3 and met4 (no met5), the 22 unused outputs routed to VGND. KLayout sky130A DRC (feol, beol, offgrid) 0 items; a metal-only connectivity check finds no open and no short.
- **Loop with layout parasitics (31 Dec):** extracted tile capacitances added to the 3.3 V loop (`sim/run_dsm2_fd_pex.py`, workflow `dsm2-v33p`, 18 jobs at OTA_SCALE 0.5); all 18 jobs done: mean output SNDR change -0.5 dB against a 1.6 to 2.7 dB seed spread, lowest output 85.5 dB with the extracted C (two seeds per cell); DC INL at most 0.34 LSB (12 bit), gain error -0.9 to -1.7 %, SNDR against level 83.9 to 49.6 dB from -1.6 to -40 dBFS (`docs/V33_PEX_LOOP.md`).
- **LVS (30 Dec):** wiring and CMFB cell match uniquely after a body-tie fix (the nwell of the four CMFB pfets had been left floating by the nwell-to-urpm fix; `docs/V33_TOP_ROUTED.md`); precheck 19 of 19 in run #222. **Not done:** LVS of block internals other than the CMFB (the decimator macro is covered by its hardening-flow LVS; fault injection and resistor lengths: `docs/V33_LVS_GAPS.md`), any simulation of the laid-out tile (the loop was not re-run with the laid-out comparator, the 8/24 switch or the routed wires); power wires are 0.34 um wide with no straps (IR drop is small (about 100 mV supply plus ground at the OTA in the worst case, 2 mA at ff/125 C; about 32 mV at the ss/-40 current), but the 0.34 um trunks leaving the stripes carry 3.8 to 4.6 mA per um of width at that worst-case DC current (1.5 mA/um or less at ss/-40): electromigration is open until compared with the SkyWater limit (`docs/V33_POWER_CHECK.md`)); the CMFB pfet lost one n-tap guard-ring bar (body tie restored by a strap; effect not simulated); the CMFB half to integrator assignment is electrically irrelevant (identical cells); coupling of the 150 to 300 um clock-phase wires into analog nodes is unchecked; no measurement on silicon.

## Analog modulator status (in the tile since 29 December)

The numbers below are from transistor-level simulation of the schematic (`sim/`, `model/`), not of the layout.

**State on 28 December 2026 (the results are split into two papers):**

- **Paper 1, 1.8 V (`paper/paper1_1v8.tex`):** the 12-bit target (about 74 dB at the decimated output) is met in simulation from 0 C at 1.62 V, at about 1.70 V at -20 C and with VDD of at least 1.74 V at -40 C; below 0 C at 1.62 V it is not met (headroom of the self-biased inverter OTA). Specification: minimum supply 1.74 V at low temperature.
- **Paper 2, 3.3 V thick-oxide loop (`paper/paper2_3v3.tex`, `docs/V33_RESULTS.md`, `docs/V33_STABILITY.md`):** same topology, devices `g5v0d10v5`, 2.97 to 3.63 V. At 0.25 V per side (0.83 of Vref = 0.3 V; half scale is 0.15 V) the decimated output is 84.3 to 89.5 dB at all nine corners (ss/tt/ff x -40/27/125 C), 0.5 to 5.7 mW, with kT/C, reference noise and an injected OTA-noise model; the loop works down to 2.7 V and fails at 2.5 V. With loop capacitors at a quarter of the 1.8 V values and a 10 pF vcm capacitor, OTA noise and lumped mismatch, ss/-40 gives 84.5 to 88.8 dB. OTA noise costs 1.7 to 3.3 dB in the loop. The vcm capacitor can be 2 pF: output 85.5 to 87.8 dB for none, 1, 2 and 5 pF at ss/-40 C and tt/125 C (`docs/V33_VCM_CAP.md`; the 2 pF thick-oxide MOS capacitor is laid out at 30.05 x 30.59 um = 919 um2 against 6,342 um2 for 10 pF MIM; `docs/V33_LAYOUT_VCMCAP.md`). The CMFB half cell (inverter + 1 MOhm) is laid out at 28.66 x 28.685 um = 822 um2, DRC, LVS and KLayout clean (`docs/V33_LAYOUT_CMFB_v3.md`), and a 1.8 V to 3.3 V up level shifter at 29.2 x 16.8 um. The blocks measured so far total about 48,000 um2 (66.6 % of the 2x2 die); area sum 57 to 62 % of the tile at caps x0.25 (67 to 72 % at set C). The capacitor arrays were redrawn on met4 (the specification forbids met5; `docs/V33_CAP_SIDE_MET5.md`) and the tile is placed, routed and through the precheck (see "Tile status"; `docs/V33_TOP_PLACEMENT.md`). Not shown: small capacitors with mismatch at the warm corners (solver stops, a 1 fF node capacitance removes them), the loop with the laid-out blocks and wires, parasitics, clock-phase timing at 3.3 V, silicon. The claim is the 12-bit level in simulation; 13 bits is marginal at the warm corners and 14 bits is not supported.
- Both papers are simulation only: one run per case, no silicon.

**Earlier state, 27 December 2026 (1.8 V loop):**

- The single-ended loop (L 1.0 / W 80 um OTA, 16x switches, Vref 0.3 V, 50 pF on vcm, real latch, kT/C and reference noise) gives 77 to 82 dB strict SNDR at half scale (0.15 V) at tt/27, tt/125, tt/-40 and ss/125, and is dead at ss/-40 (1.62 V). Its limit is a second harmonic from the static transfer curve of the OTA (`docs/HD2_FINDING.md`).
- A pseudo-differential loop of two such loops with a transistor common-mode feedback (`docs/FDOTA_CMFB.md`) removes the second harmonic (HD2 -88 to -101 dBc), runs at ss/-40 and gives 81 to 90 dB strict in-band SNDR at half scale over tt/125, ss/125, tt/-40, ss/-40 and tt/27, at 2.4x the single-ended supply current. One simulation per case; five lumped-mismatch draws at tt/125 give 81.7 to 87.1 dB.
- **At the decimated 16-bit output** (CIC3, R = 256, 4 kS/s; python model of this decimator, not yet compared with the Verilog) the figure is 81 to 86 dB at four corners, but **76.5 to 77.1 dB at ss/-40 (1.62 V)** and **64.7 dB at ss/-40 with 83 % of full scale**. The cause is the third harmonic of the tone (HD3 -59 dBc at half scale, -44.6 dBc at 0.25 V), which is outside the 2 kHz band and is folded into it by the decimation. HD3 falls as the OTA current rises (11 uA at ss/-40: -59 dBc; 69 uA at 1.8 V: -84 dBc); wider header/footer devices and low-threshold core devices do not fix it. See `docs/CIC3_OUTPUT_FINDING.md` and `docs/DIFF_LOOP_STATUS.md`.
- So the 12-bit target (about 74 dB) is met in simulation at tt/125, ss/125, ff/125 and tt/-40 (84.8 to 90 dB at 83 to 90 % of full scale) and at ss/-40 only for **VDD of at least 1.74 V** (81.3 dB at 83 % of full scale; the 74 dB line is crossed at about 1.71 V). At 1.62 V it is **not met** (ss/-40 54 to 65 dB, ss/0 66.6 dB, tt/-40 68.8 dB at 83 % of full scale). The specification is a minimum supply of 1.74 V at low temperature.
- Not modelled in the 1.8 V loop: OTA device noise in the transient (an AC estimate gives 74.7 to 80.8 dB at the output), device-level mismatch, real clocks, layout parasitics. Full-scale input is tested only at 0.25 to 0.27 V (83 to 90 % of full scale) in a few cases.

## Other OTA topologies and related work (27 Dec)
- Common-source OTA (PMOS current-source load): decimated output 32 to 75 dB in 28 runs, only ff/-40 passes: negative. Push-pull OTA: 39 to 70 dB, 199 to 353 uA: negative. 5T OTA of tt-vco-adc: static screen only, in-loop run failed for an unfound reason: inconclusive (`docs/OTA5T_SCREEN.md`).
- tt-vco-adc (Z. Zhang, arXiv:2612.18739) is cited in the paper; see `docs/RELATED_WORK.md`.
- **Temperature map at 1.62 V (27 Dec, 12 runs):** 12 bits holds from 0 C (half scale) and at 27 C (83 %); fails for ss at -20 C (73.0/66.4 dB) and -30 C (69.8/57.0 dB). Supply 1.70 V restores -30 C (76.1 dB). See `docs/TMIN_FINDING.md`.

## Clock-phase check (3.3 V)
Generator plus up shifters plus 20 switch gates, 13 corner and supply combinations: all non-overlap gaps positive (minimum 0.13 ns at 50 %, 1.17 ns with gate thresholds). See `docs/V33_CLOCK_PHASES.md`.

## Why switched-capacitor
Accuracy comes from capacitor ratios (12-bit INL at most 0.12 / 0.19 / 0.34 LSB at ss/-40, tt/27, tt/125, no calibration); the noise is kT/C and is set by the capacitor size; the time constants follow the clock, so the SNDR holds across corners (84.3 to 89.5 dB over nine corners); MIM capacitors and transmission gates are linear in plain CMOS; a 1-bit feedback DAC is inherently linear. Costs: OTA settling limits the clock and the band, the capacitors set the tile area, the OTA draws static current (0.5 to 5.7 mW), and the switches need care for on-resistance and charge injection. See the README for the comparison with a VCO-based ADC.

## AI disclosure
Claude (Anthropic; free account, used through Claude Code) wrote the simulation and analysis scripts, the workflow files and the figures, and drafted and edited the paper, the README and the other documents in this repository (including the layout-checking and parasitic-extraction helper scripts). The author, Alexander Co Abad, specified the design, directed and reviewed the work, and is responsible for its content. Results in this repository are simulation results unless stated otherwise; nothing is measured on silicon. The same statement is in the Acknowledgment of the paper (IEEE policy on AI-generated content).
