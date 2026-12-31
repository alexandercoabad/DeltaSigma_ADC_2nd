# Voice band (4 kHz) with the 3.3 V loop (1 Jan 2027)

**Question.** The tile is specified for a 2 kHz band (fclk 1.024 MHz, OSR 256, CIC3 R = 256, 4 kS/s). With about 10 dB of SNDR margin over the 74 dB (12-bit) target, can the band be widened to the voice band?

## 1. What the loop alone gives (from existing bit streams, no new simulation)
Strict SNDR of the bit streams of the dsm2-v33p runs with the extracted capacitances (mean of seeds 1 and 2; 625 Hz tone at 0.25 V per side; noise integrated up to the band edge):

| band edge | SS/-40 C | TT/27 C | TT/125 C |
|---|---|---|---|
| 2 kHz (now) | 84.5 | 83.5 | 81.5 |
| 3.4 kHz (voice) | 81.7 | 80.7 | 79.9 |
| 4 kHz | 81.1 | 80.2 | 79.0 |
| 6 kHz | 75.6 | 75.7 | 76.6 |
| 8 kHz | 72.1 | 71.7 | 71.0 |

The bit stream stays above 74 dB up to about 4 kHz with 5 to 7 dB to spare, and to about 6 kHz with 1.5 to 2.6 dB. These numbers use a low-frequency tone only.

## 2. What limits it: the decimator, not the loop
The hardened macro is CIC3 with R = 256, so the output is 4 kS/s and the usable band ends at 2 kHz (aliasing above). A 4 kHz band needs 8 kS/s, that is R = 128 (OSR 128).

- `src/cic3.v` is parameterised: `LOG2R = 7` gives R = 128 and a register width of 22 bits (25 now).
- RTL check done: `tb/tb_cic3_r128.v` with `cic3 #(.LOG2R(7))` on the 8192-bit stream of dsm2-v33p tt/27 (seed 1, extracted C) gives 63 output words that are bit-identical to the Python CIC3 model with R = 128 (`iverilog`; the output phase is the last clock of each block, as for R = 256).
- Not done: the serial output (`cic3q_ser`, OUTW = 16: the top 16 of 22 bits) and `project.v` at LOG2R = 7, the gate-level and fault tests, the hardening of the macro (Tiny Tapeout GitHub flow) and its placement in the tile. The macro footprint should shrink slightly (3 fewer register bits per stage), so the tile floorplan can stay, but every step after the RTL (hardening, tile route, DRC, LVS, precheck, power check) would have to be run again. The frame is 16 bits in 128 clocks, so the serial output still fits.
- Passband droop of the CIC3 (sinc^3) is -8.3 dB at 3.4 kHz with R = 128 (f / fs_out = 0.425) and -11.7 dB at the 4 kHz band edge, the same as -11.7 dB at 2 kHz with R = 256 today. The macro does not correct it, so a voice application needs a compensation filter after the decimator, and the SNDR figures above (bit-stream, before the filter) do not include it.

## 3. Tone check in the voice band (workflow dsm2-v33s, jobs T0 to T3)
A 3 kHz tone (bin 24) with osr=128 (band 4 kHz) at SS/-40 (2.97 V), TT/27, TT/125 (0.25 V per side) and TT/27 (0.15 V). Results go here after the run; the target is at least 74 dB in the 4 kHz band.

## 4. Other approach (not pursued)
Doubling the clock to 2.048 MHz at OSR 256 also gives 4 kHz without a new decimator, but halves the settling time, and the 1.8 V clock generator and level shifters were not checked at that rate.
