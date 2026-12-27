# Decimated output of the differential loop, and the spur that is a third harmonic (27 Dec 2026)

`sim/cic3_eval.py` is a python model of `src/cic3.v` (R = 256, order 3, 25-bit word) and `src/cic3_adc_out.v` (top 16 bits of the 24-bit range, saturated). It was run on the saved bit streams of `dsm2-fd4`, `dsm2-fd5`, `dsm2-fd6` and `dsm2-spur` (N = 8192 clocks, tone bin 7 = 875 Hz unless stated). The output rate is 4 kS/s, so a record gives 32 output samples (about 29 after the filter settles); the SNDR is the power of a sine fit of the known tone against the residual, taken at 16 decimation phases (median and range). It is a consistency check, not a precision measurement, and **the python model has not been compared with the Verilog**.

## 1. Output SNDR against in-band SNDR

Tables: `results/hd2/fd4/cic3_output.md`, `results/hd2/fd5/cic3_output.md`, `results/hd2/fd6/cic3_output.md`, and the `dsm2-spur` summary.

- tt/125, ss/125, tt/-40, tt/27 (bin 9): output SNDR 81 to 86 dB at half scale (0.15 V per side), within about 3 dB of the in-band strict SNDR; the 16-bit rounding costs 0.5 to 1.2 dB.
- Five random-mismatch draws at tt/125 (fd6): 83.2 to 84.5 dB at the output (81.7 to 87.1 dB in band).
- **ss/-40 (1.62 V): 76.5 to 77.1 dB at the output in all five records (fd4, three fd5 variants, fd6 nf4), against 83.8 to 89.5 dB in band.** The 12-bit line is 74 dB.

## 2. The decimator has no guard band

The output rate is 4 kS/s and the signal band 2 kHz, so the output Nyquist frequency is the band edge. A CIC3 is almost flat up to a few kHz and has nulls only at multiples of 4 kHz. Everything the modulator puts between 2 and 4 kHz therefore folds back into the 0 to 2 kHz band. The in-band SNDR of the modulator does not count it. The output SNDR does. At tt/125 the noise in 2 to 4 kHz is already about as large as the noise in 0 to 2 kHz (-81 against -83 dB re an ideal half-scale tone), which costs about 2 to 3 dB; harmonics of tones above about 670 Hz (third harmonic above 2 kHz) are counted at the output and not in band.

## 3. The ss/-40 spur is the third harmonic of the tone (dsm2-spur, 27 Dec)

In every ss/-40 record the largest bin below 4 kHz is at 2625 Hz, about -59 dBc re the 875 Hz tone. First reading (an idle tone or limit cycle at 11 uA) was wrong. `dsm2-spur` (7 of 12 jobs delivered; results/hd2/spur/) shows:

| test | result |
|---|---|
| input about zero (3 mV) | no spur at 2625 Hz (largest bin 3625 Hz, -88 dB re an ideal half-scale tone); not an idle tone |
| tone moved from bin 7 to bin 11 (1375 Hz) | spur moves with it: HD3 at 4125 Hz is -57 dBc; nothing at 2625 Hz |
| ss/-40, 0.15 V per side | 3 x 875 = 2625 Hz, HD3 -59 dBc (11 uA) |
| ss/-20 and ss/0 (1.62 V) | HD3 -63.7 dBc (17 uA) and -69.2 dBc (28 uA): it grows as the current falls |
| ss/-40 at 1.8 V (69 uA) | HD3 -83.8 dBc, output SNDR 85.3 dB |
| ss/-40, 0.25 V per side (83 % of full scale) | HD3 **-44.6 dBc**, output SNDR **64.7 dB** (in band 89.9 dB) |
| tt/125, 0.27 V per side (90 % of full scale) | HD3 -78.0 dBc, output SNDR 86.4 dB |

HD3 rises by 14 dB for an amplitude step of 4.4 dB (0.15 to 0.25 V), faster than the 8.9 dB of a pure cubic term, so there is also compression of the signal swing. HD2 stays at -89 to -101 dBc in all runs, so the differential structure still removes the even order; the odd order is not removed by the structure.

The spur table of the first version of `dsm2-cic` started its search window at 4 kHz (2 x band_bins) and would have missed it; the window now starts at the band edge. The `dsm2-cic` runs (N = 32768 and 16384) were killed by the runner (exit 143) and gave no data. The cause was memory: ngspice kept every node in memory (9.8 of 15.7 GB at N = 4096 in `dsm2-spur2`, about 2 MB per clock); `sim/run_dsm2_fd.py` now saves only nine vectors (`docs/SPUR_FINDING.md`). The long record is no longer needed to answer the spur question.

## 4. What it means (updated after dsm2-spur2, dsm2-lvt, 27 Dec)

- At ss/-40 and 1.62 V the decimated output is 76.5 to 77.1 dB at half scale, and 54.0 to 64.7 dB at 83 % of full scale (64.7 dB at tone bin 7, 58.2 dB at bin 3, 54.0 dB at bin 5: HD3 folds to a different place for each tone, and the lvt base run at bin 5 is 44.8 dB in band). The 12-bit line is 74 dB.
- At tt/125, ss/125, ff/125 and tt/-40 the output is 84.8 to 87.9 dB at 83 % of full scale (tt/125 at 90 %: 86.4 dB). The failure is confined to the cold slow corner in the data so far.
- Widening the header and footer (60/20 to 120/40 and 240/80 um) does not change the current (11, 11, 11 uA) or HD3 (-58.7, -58.6, -58.7 dBc). The quiescent current of one OTA is 1.3 uA at ss/-40 (1.62 V) and rises 9 times between 1.62 and 1.8 V; the core devices limit it, not the header (`docs/OTA_BIAS_DC.md`).
- Low-threshold core devices raise the cold current 20 to 45 times but make the loop worse at every corner (lower DC gain), and ss/-40 fails with them as well (`docs/LVT_FINDING.md`).
- **dsm2-vmin (27 Dec, inverter OTA, tone bin 5):** ss/-40 at 0.25 V per side gives output SNDR 61.5 / 71.9 / 81.3 / 86.7 dB at 1.66 / 1.70 / 1.74 / 1.80 V (Idd 13 / 21 / 35 / 69 uA) and at 0.15 V 66.7 / 74.2 / 81.9 / 86.4 / 83.6 dB at 1.62 / 1.66 / 1.70 / 1.74 / 1.80 V. HD3 explains it (-62.5 dBc at 1.70 V, -84 at 1.80 V). The 74 dB line at 83 % of full scale is crossed at about 1.71 V. **Specified fix: minimum VDD of 1.74 V at low temperature** (7 dB of margin; -3 % on 1.8 V instead of -10 %).
- At 1.62 V and 0.25 V the output is also 66.6 dB at ss/0, 68.8 dB at tt/-40 and 60.0 dB at ss/-20 (79.4 dB at 1.70 V); ss/125 passes (87.9 dB). Where 1.62 V starts to pass between 0 and 125 C is not mapped.

## 5. Not known

The temperature below which 1.74 V is needed (ss at 27 and 85 C, tt at 27 C, 1.62 to 1.74 V); mismatch at the cold corners (fd6 jobs not delivered); the python model against the Verilog; full-scale (above 90 %) behaviour at any corner.
