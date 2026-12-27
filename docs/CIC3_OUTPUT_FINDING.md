# Decimated output of the differential loop (27 Dec 2026): first look and a spur outside the band

`sim/cic3_eval.py` is a python model of `src/cic3.v` (R = 256, order 3, 25-bit word) and `src/cic3_adc_out.v` (top 16 bits of the 24-bit range, saturated). It was run on the saved bit streams of `dsm2-fd4` (N = 8192 clocks, tone bin 7 = 875 Hz). The output rate is 4 kS/s, so a record gives 32 output samples (about 29 after the filter settles); the SNDR is the power of a sine fit of the known tone against the residual, taken at 16 decimation phases (median and range). It is a consistency check, not a precision measurement, and the python model has not been compared with the Verilog.

Table (results/hd2/fd4/cic3_output.md): output SNDR is 82.4 to 85.0 dB at tt/125, ss/125, tt/-40 and tt/27 (bin 9) and within about 3 dB of the in-band strict SNDR of the modulator; the 16-bit rounding costs 0.5 to 1.2 dB against the unrounded 25-bit word at 0.15 V per side.

One case does not agree: ss/-40 (1.62 V) reads 87.1 dB in band but 76.9 dB (75.8 to 77.6 over the phases) at the output. Its bit stream has a spur at bins 20 to 22 (about 2.6 kHz, -59 dBc re the tone, against -78 dBc for the 2 to 4 kHz region at tt/125), just outside the 2 kHz band. The in-band SNDR of the modulator does not see it; the decimation by 256 folds it back into the band (4 kS/s output). 76.9 dB is still above 74 dB but the margin is 3 dB, not the 13 dB of the in-band number.

What is not known: whether the spur is a property of the loop (an idle tone or limit cycle at that corner and bias, where the loop draws only 11 uA) or of this one 8192-clock record; one seed. `dsm2-cic` runs N = 32768 (128 output samples) at ss/-40 with two seeds, tt/125 and tt/-40, and prints the largest bin between 2 and 6 kHz.
