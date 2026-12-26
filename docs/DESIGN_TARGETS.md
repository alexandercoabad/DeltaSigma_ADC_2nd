# Design targets: 12 bit, OSR 256, R = 256, 1.024 MHz clock, 2 kHz band

Primary target: a 2nd-order 1-bit switched-capacitor delta-sigma loop with a CIC3 decimator (R = 256), **12 bit = about 74 dB SNDR (the loop is asked for more; the output code is 16 bit)**, clocked at **1.024 MHz** for a **2 kHz band** (4 kS/s out).
Later test (same OSR 256, same R = 256, only the clock doubles): **2.048 MHz, 4 kHz band, 8 kS/s out**. Nothing below is measured. Behavioural models only, N = 65536, -6 dBFS, median of 3 seeds, Vref 0.4 V single-ended, Hann FFT.
Scripts: `model/sweeps/s8_osr256.py` (results `model/results/results_osr256.txt`), `model/sweeps/s9_cic_osr256.py` (`results_cic_osr256.txt`). The OSR 512 version of this file is `DESIGN_TARGETS_OSR512_old.md`.

## Decisions (24 Dec 2026)
1. **OTA: the custom 20/20 um, L 0.5 um self-biased inverter OTA of the 1.8 V project** (gain 107 to 125 over TT/SS/FF, 36 uA). The standard-cell inverter (gain 13 to 24) is out: 63 to 73 dB ideal.
2. **Output code wider than 12 bit, sent serially.** Default `OUTW = 16` (`rtl/cic3_adc_out.v`), shifted out MSB first with a frame sync by `rtl/cic3_serial.v` (one 16-bit word per 256 clocks, so it fits in the 4 kS/s frame at 1.024 MHz and at 2.048 MHz). 12 bit stays available (`OUTW=12`) and the check passes for 12, 14 and 16.

## Margin over 74 dB
The 1.8 V first-order project lost 5 to 15 dB against its behavioural loop once extracted, and its clock-generator netlist alone moved it by up to 19 dB, with erratic run-to-run spread. Ask the behavioural model for 85 to 90 dB so that a 10 to 15 dB loss still leaves about 74.

## Working point (behavioural, OSR 256)
| Parameter | Value | Result |
|---|---|---|
| Loop | 2nd order, 1 bit, a1 = a2 = 0.5, integrator limit +-1.5 Vref | 91.5 dB (Cs 4 pF, gain 117, -6 dBFS) |
| Cs | 4 pF single-ended | 0.5 / 1 / 2 / 4 / 8 pF: 84.7 / 87.4 / 89.5 / 91.5 / 93.1 dB. Differential is about +2 dB at the same Cs. |
| Integrator limit | a1 = 0.5 needs +-1.5 Vref (43.7 dB at +-1.0). a1 = 0.35, a2 = 0.5 works at +-1.0 (90.6 dB, 35.4 at +-0.8). a1 = a2 = 0.25 works at +-0.8 (85.4). | S8c |
| OTA DC gain | 13 / 18 / 24 / 30 / 60 / 100 / 117 / 300: 63.3 / 67.8 / 72.6 / 75.6 / 85.4 / 90.1 / 91.5 / 93.0 dB | S8a |
| Input | -12 / -6 / -4.4 / -3.1 / -1.9 dBFS: 86.1 / 91.5 / 92.4 / 90.5 / 89.6. Usable up to about 0.7 Vref. | S8d |
| Reference noise (white, per clock) | 0 / 50 / 100 / 200 / 500 uV: 91.5 / 89.1 / 85.3 / 80.7 / 73.3 dB. Keep it below about 100 uV rms. | S8e |
| Comparator offset (of Vref) | 0 / 1 / 5 / 10 %: 91.0 / 90.4 / 89.3 / 85.3 dB. Not a concern. | S8f |
| OTA settling (ASSUMED OTA: gm 0.5 to 1 mS, 36 to 72 uA, CL 5 pF, beta 0.7, 45 % of the period) | 1.024 MHz and 2.048 MHz are the same: 89.5 dB at Cs 4 pF. Settling is not the limit at either clock under these assumptions. | S8g |

## Standard-cell inverter as the OTA
The self-biased standard-cell inverter measured DC gain 13 to 24 (ngspice, TT/SS/FF), against 107 to 125 for the custom 20/20 um, L 0.5 um OTA.
At OSR 256 that gives 63 to 73 dB ideal, **below the 74 dB target before any extraction loss**. Gain 30 is marginal (75.6 dB), gain 60 or more is needed for 85 dB. A standard-cell integrator needs more gain (cascode or a two-stage chain of inverters) to meet 12 bit. Only DC gain was measured; settling and noise of that inverter were not.

## Output code width
CIC3, R = 256: 25-bit registers (3 log2 R + 1), word range 0 .. 2^24. On a noiseless ideal loop the CIC3 words give 129 / 115 / 105 dB over the lowest 1/4, 1/2 and all of the 0 .. 2 kHz band at -6 dBFS, so the decimator is not the limit (CIC4 adds about 3 dB at the band edge at -6 dBFS and nothing at -3 dBFS).
**The code width was the limit at 12 bits.** A truncated 12-bit code gives 73.7 / 71.9 / 68.5 dB over the same three sub-bands at -6 dBFS (75.7 / 73.1 / 70.3 at -3.1 dBFS), because an ideal 12-bit quantiser is 74 dB at full scale and 68 dB at -6 dBFS. A 14-bit code gives 85 / 83 / 80 dB and a **16-bit code gives 98 / 95 / 92 dB** at -6 dBFS (85.5 / 83.6 / 83.0 at -3.1 dBFS, where the loop itself limits), so 16 bits no longer limits anything the loop can deliver. A 12-bit code only reaches 74 dB near full scale.
A Tiny Tapeout tile has 8 digital outputs, so the code leaves through `rtl/cic3_serial.v` (`sdo`, `fs`; clocked by the same clk). `make cic3` compares the serial stream with the parallel codes (127 words) and fails if they differ (checked by breaking the serializer).

## 2.048 MHz / 4 kHz later test
Same OSR, so the behavioural numbers above carry over unchanged, and the RTL is unchanged (R = 256, 8 kS/s). Only the clock changes (`tb/tb_cic3.v`: half-period 488 ns for 1.024 MHz, 244 ns for 2.048 MHz). What can differ is analog: settling, clock-generator dead time and comparator speed. The 1.8 V first-order schematic lost tones above 1.5 MHz, so treat 2.048 MHz as an open question to test, not as a prediction.

## Open items (nothing below has been measured)
1. Real OTA output swing, gm, load and bias at 1.8 V and its gain: the 20/20 um, L 0.5 OTA has gain 117 at TT and 36 uA in the 1.8 V project.
2. Capacitor area at Cs 4 pF (about 18 to 20 pF in total) and the tile size.
3. Clock generator timing at 1.024 MHz and 2.048 MHz.
4. Serial pin assignment on the tile (sdo, fs, plus dvalid if wanted) and whether a bit clock output is needed; not decided.
5. Decimator macro size: no synthesis run yet.

## Status (26 Dec 2026)
Transistor-level working point D (16x switches, OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch), simulation only, no layout:
- Strict SNDR (only the tone's three bins are signal, window-weighted mean): tt/27 tone bin 9 97.3 dB, noiseless (re-evaluated from the saved stream, `BIN1_FINDING.md`). ss/-40 with kT/C and 100 uV reference noise, tone bins 6, 7 and 8, three seeds each: 76.4 to 84.2 dB, mean 80.0 (`SS40_FINDING.md`). Target 74 dB.
- Not yet re-evaluated in strict form: tt/125, ss/125, ff/-40, tt/-40 (the 81.8 to 91.4 dB noiseless table is tone bin 3 with bins 0 to 6 as signal, which flatters by about 6 dB at the base point). The ss/-40 at 2.048 MHz and 1.536 MHz failures are real (complete records).
- Cost: mean analog supply current 3.1 to 3.6x the earlier point (283 uA at tt/27). Area of the larger switches, the 80 um OTA and the 50 pF vcm capacitor is not measured.

## Status (27 Dec 2026)
- The strict single-ended result at tt/125 is 73.7 dB (L 0.5) or 77.0 dB (L1_W80) at 0.15 V, limited by a second harmonic from the static curve of the inverter OTA (`HD2_FINDING.md`, sections 1 to 6). L1_W80 at ss/125, tt/27 and tt/-40: 78.5, 82.2, 79.0 dB, one seed; at ss/-40 it starts dead (no result).
- A pseudo-differential loop with a strong common-mode feedback gives 83.9 to 86.8 dB strict at tt/125, ss/125, ss/-40, tt/-40 and tt/27 (bin 9) and 91.8 dB at 0.25 V, HD2 -88.6 dBc or lower, 1 to 3 % mismatch costing 0 to 3 dB. The feedback is behavioural (1 mS; 0.3 mS is not enough), supply current 1.7x, area about 2x (`HD2_FINDING.md` section 9, `FD_FINDING.md`).
- Layout: single-ended point-D cells (OTA core 80 um, vcm replica, 16x switch, StrongARM latch, 50 pF MIM) were drawn with DRC and LVS in `layout_pointD`; no differential layout and no common-mode feedback circuit exist.
- New open items: (1) a real switched-capacitor common-mode feedback and its noise, power and area; (2) Monte Carlo mismatch; (3) strict multi-seed numbers at all corners for the differential loop; (4) decide single-ended with a reset or differential before the OTA layout is frozen.
