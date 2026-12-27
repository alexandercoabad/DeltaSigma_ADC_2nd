# Temperature map at 1.62 V (dsm2-tmin, 27 December 2026)

12 runs, N = 8192, one seed, inverter OTA, differential loop with transistor CMFB, cvcm 50 pF, Vref 0.3 V. Output = python model of cic3.v (16-bit word, median of 16 phases; not compared with the Verilog; about 29 samples per record). Target 74 dB.

| corner | VDD (V) | amplitude per side (V) | tone bin | in-band strict (dB) | output (dB) | Idd (uA) |
|---|---|---|---|---|---|---|
| ss, 27 C | 1.62 | 0.25 | 5 | 71.2 | **80.0** | 60 |
| ss, 0 C | 1.62 | 0.15 | 5 | 69.7 | **78.7** | 28 |
| ss, -20 C | 1.62 | 0.15 | 5 | 63.7 | 73.0 | 17 |
| ss, -20 C | 1.62 | 0.20 | 5 | 57.2 | 66.4 | 17 |
| ss, -20 C | 1.66 | 0.25 | 5 | 59.8 | 69.0 | 24 |
| ss, -30 C | 1.62 | 0.15 | 5 | 60.7 | 69.8 | 14 |
| ss, -30 C | 1.62 | 0.15 | 7 | 84.1 | **79.3** | 14 |
| ss, -30 C | 1.62 | 0.25 | 5 | 47.8 | 57.0 | 13 |
| ss, -30 C | 1.66 | 0.25 | 5 | 56.0 | 65.1 | 17 |
| ss, -30 C | 1.70 | 0.25 | 5 | 67.8 | **76.1** | 29 |
| tt, -20 C | 1.62 | 0.25 | 5 | 71.5 | **80.3** | 29 |
| tt, -30 C | 1.62 | 0.25 | 5 | 65.0 | 74.3 | 20 |

## Reading
- **At 1.62 V** 12 bits (output >= 74 dB) holds for ss at 27 C (83 % of full scale) and at 0 C (half scale; earlier 66.6 dB at 83 %). It does not hold for ss at -20 or -30 C: 73.0 / 66.4 dB at -20 C, 69.8 / 57.0 dB at -30 C; the 79.3 dB at -30 C needs the tone on bin 7.
- **With more supply**: ss/-30 C at 1.70 V gives 76.1 dB at 83 % (2 dB margin); ss/-20 C at 1.70 V gave 79.4 dB (earlier run). The 1.74 V specification keeps its margin.
- **In-band vs output**: for tone bin 5, HD3 is on bin 15, inside the 2 kHz band; CIC droop cuts it by about 9 dB at the output, so the output column is about 9 dB above the in-band column on every bin-5 run. On the strict in-band measure even ss/-30 C at 1.70 V fails (67.8 dB). Tone bin changes the result by up to about 10 dB (ss/-30 C, half scale: 69.8 at bin 5, 79.3 at bin 7).
- **Claim supported**: 12 bits from 0 C (half scale) at 1.62 V; at -20 C needs VDD >= 1.70 V; at -30 C VDD >= about 1.74 V. Not supported: 12 bits at 1.62 V at -20 or -30 C.
- **Caveats**: single seed per point; no device noise, no device-level mismatch; the tone bins and amplitudes are not a full grid (ss/-20 C bin 7 and ss/0 C at 83 % with bin 7 not run).

Files: `results/hd2/tmin/` (json, bit streams, summary.md, output_sndr.md).
