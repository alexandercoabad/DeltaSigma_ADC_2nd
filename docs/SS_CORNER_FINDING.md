# RESOLUTION (24 Dec, `dsm2-ss-gap`, N = 8192, comparator gain 30000): there is no ss/125 gap

With the comparator gain raised from 300 to 30000 the ss/125 loop is the same as tt/27 within the scatter of the test:

| case | N+D to bin 64 | floor 8-16 | floor 16-32 | HD2 | HD3 | bit != feedback / mid-level |
|---|---|---|---|---|---|---|
| ss/125 ref (4x, 50 pF) | 67.7 | -77.4 | -65.3 | -72.6 | -86.1 | 0 / 1 |
| tt/27 ref | 68.5 | -77.9 | -65.1 | -78.3 | -93.4 | 0 / 1 |
| ss/125 half clock, ideal switches, 2x second OTA, earlier sampling end, smaller Vref | 67.3 to 69.3 | -76.9 to -78.8 | -65.0 to -67.5 | -72.3 to -75.6 | -84.4 to -90.0 | 0 / 0 to 4 |

* All seven cases agree. Neither settling (half clock), the switches (ideal Ron), the second OTA nor the output swing changes anything, so none of them was limiting. The earlier 50.5 dB (and the 66.2 dB after repairing one bit) came from the behavioural comparator (gain 300, no regeneration), not from the circuit.
* Mismatches between the bit and the feedback: 0 in all cases. The single mid-level latch samples left (0 to 4 of 8192) all resolved the same way for the decimator and the DAC.
* Only HD2 differs a little (-72.6 at ss/125 against -78.3 at tt); single bins carry +-5 dB, so this is not a finding. The 2 kHz SNDR values are in the run JSON files (not in the summary table): quote those, with the mismatch count.
* `sim/dsm2_sc.py` now defaults to `comp_gain = 30000`. The `sim/ota_gain.py` check (OTA DC gain 98 at ss/125 against 116 at tt) is consistent with this.
* Open, not shown: the real comparator/latch of the chip (offset, metastability) is not modelled; a regenerative latch is still needed in the design.

# ss/125 C corner: the 50.5 dB record was one metastable comparator sample (root cause found 24 Dec)

**Result.** The ss/125 N = 8192 run (50.5 dB) contains a single bad sample, number 2529 of the analysed record. At that clock the comparator input out2 - vcm is -5.6 mV at 0.15 T and -0.6 mV at 0.20 T, when the latch closes. The behavioural comparator (`tanh`, gain 300, `dsm2_sc.py`) has no regeneration, so the latch node `h` holds a mid-level 0.76 V. The bit buffer then reads it as low (q = 0.018 V, the bit the decimator sees, -1) while the DAC multiplexer is only partly switched (dac = 0.967 V against 0.317 / 1.119 V for a clean -1 / +1, so the feedback is about +0.6). One sample where the output bit and the feedback disagree by about 1.6 is a spectral impulse: a flat floor of -60.5 dBc per N = 8192 bin, with a perfectly linear phase (residual 0.045 rad) that places it at sample 2528.8.

**Evidence** (my re-simulation of this run with ngspice 42 and the Sky130 models reproduced your bit stream exactly up to that point):
* flipping that one bit takes the record from 50.5 to 66.2 dB, and the floors from -54.5 / -53.9 dBc per bin to -69.1 / -64.5 (8-16 / 16-32), the same as the healthy runs;
* the waveforms at that sample show the mismatch; it is the only one in 2545 samples (46 samples have a mid-level latch node, all but this one resolved correctly).
The remaining gap to tt (66.2 against 84.2 dB) is not explained by this event.

**Not a switch, OTA or vcm problem.** The nine ss/125 N = 2048 cases show healthy floors for the real 4x switches, ideal switches, 8x switches, 200 pF and only-input / only-DAC switches. Phase-linearity analysis of the cvcm-0, 1x and 4x records shows real, spread-out degradation there (no impulse). `sim/find_glitch.py` separates the two cases.

**Other flat-floor results (x16, amp0p1, idealota in the 24 Dec summary)**: their floors are flat between 8-16 and 16-32, the impulse signature, so they may be the same kind of event. Not shown: I do not have their bit streams. Run `python3 sim/find_glitch.py <run>_bits.npy`, or read the new `latch` column of the summary.

**What changed in this patch**
* `sim/run_dsm2.py` now saves `v(dac)` and `v(h)` and reports `n_feedback_mismatch`, `n_latch_midlevel` and the first mismatching sample numbers in the result JSON.
* `sim/find_glitch.py`: impulse detector for a saved bit stream (position from the phase slope, best single-bit repair, SNDR before and after).
* `sim/summarize_ss.py`: adds the floor columns and the mismatch counts.
* Workflow `dsm2-ss-diagnose`: cases `ref_gain3000` and `ref_gain30000` (the existing `comp_gain` option) test whether a sharper comparator removes the event. Not verified yet: my own runs of that are still going at the time of writing.

**Fix options**
1. Model: a regenerative latch (cross-coupled inverters) or a much higher `comp_gain`. A higher gain narrows the metastable window but cannot remove it.
2. Always: report SNDR together with the mismatch count and never let a record with a mismatched sample stand as a corner result; repair or rerun with a different tone/N.
3. Design: a real latch resolves to a rail, so the decimator and the feedback agree and the error is only a wrong decision, which noise shaping handles. The first-order tile's comparator does not use this behavioural model.

## Earlier analysis (kept for reference; the harmonic reading in it was wrong)

Source: the `dsm2-loop` corner runs (transistor-level 2nd-order loop, 4x switches, 50 pF on vcm, N = 8192, tone bin 3), bit streams analysed with `sim/diag_metrics.py` and `sim/summarize_ss.py`. Nothing was re-simulated.

**Correction.** An earlier version of this note said the ss/125 error was flat harmonics (HD2 to HD5 all about -55 dBc) pointing to a sharp, level-dependent nonlinearity. That was wrong. The "harmonic" windows were three bins wide and simply read the noise floor: in the ss run the harmonic bins (6, 9, 12, 15) are at -59.0 / -60.2 / -60.6 / -60.5 dBc and their neighbours (7, 8, 10, 11) at -60.4 to -60.7 dBc. There are no harmonic peaks. The error is a **white floor of about -60.5 dBc per N = 8192 bin**.

## Noise floor, same definition as the ss_* table (mean power per N = 2048 bin, relative to the tone power; N = 8192 runs converted to N = 2048 bins)
| run | 8-16 | 16-32 | 64-128 | SNDR (2 kHz) |
|---|---|---|---|---|
| tt / 27 C, N = 8192 | -77.3 | -66.3 | -42.4 | 84.2 dB |
| ff / -40 C, N = 8192 | -73.3 | -66.8 | -42.4 | 71.6 dB |
| **ss / 125 C, N = 8192** | **-54.5** | **-53.9** | -41.5 | **50.5 dB** |
| 4x, 50 pF, tt, N = 2048 (width-4 = cvcm-50) | -82.3 | -67.4 | -40.6 | |
| 1x, 50 pF, tt, N = 2048 | -67.3 | -66.7 | -42.9 | |
| no vcm capacitor, 4x, tt, N = 2048 | -50.0 | -61.3 | -40.7 | |
| pasted ss_ideal / ss_base / ss_x8 / ss_c200 (not reproduced here, see below) | -74.1 / -81.2 / -77.3 / -74.6 | -67.2 / -67.2 / -67.1 / -65.4 | -42.2 / -41.7 / -42.7 / -43.6 | |

## What follows
* The definition reproduces: the 64-128 range (the shaped quantization noise, a property of the loop) is -40.6 to -43.6 in every run, including the pasted ones, and 16-32 is -66 to -67 in every healthy run.
* The pasted ss runs (N = 2048) have healthy floors: 8-16 at -74 to -81, 16-32 at -65 to -67. That is the same as tt. The ss/125 N = 8192 corner run is the outlier: its floor is 13 to 28 dB higher at 8-16 and 16-32 (-54.5 / -53.9). Of the runs here only "no vcm capacitor" and "1x switches" also show a raised 8-16 floor (-50.0, -67.3).
* Among the pasted runs, ideal switches (-74.1) are not better than the real 4x switches (-81.2); with only 8 bins in the 8-16 range the scatter is a few dB, so the four cases are the same within noise. Nothing in these four points to the switches, the OTA width or the vcm capacitor at that frequency range.
* The 50 dB loss is therefore not reproduced by the new ss runs in these bins. The ranges pasted (bins 8 and up of N = 2048, that is 4 kHz and up) do not include the 2 kHz band itself (bins 1 to 4), so they cannot confirm or exclude the SNDR loss. It may also depend on N or the tone (N = 8192, 375 Hz against N = 2048, 1500 Hz).
* White floor in a noiseless transient simulation: the loop's own shaped noise rises with frequency; a flat floor 13 to 28 dB above it from 4 kHz to 16 kHz means a broadband error added in this run (bit errors, or noise-shaping lost for part of the record), not a smooth nonlinearity. I have not found the cause.

## To do
1. Run `dsm2-ss-diagnose` with N = 8192 (case `ref_x4_c50` first): does the 50.5 dB return? If not, the corner result was a one-off (a single deterministic run of a loop that is sensitive to small changes, as in the first-order loop).
2. The table printed by `sim/summarize_ss.py` now includes the three floor ranges, so the ss_* runs can be compared directly.
3. Look at the time domain of the failing record: is the extra noise spread over the whole record or concentrated in a burst (an overload or start-up episode)?

## Problems with the data set in the zip
* The `cvcm` and `width` runs report SNDR = inf (N = 2048, 4 band bins, tone at bin 3: no noise bins left). Their floors and harmonics from the bit streams are valid.
* `dsm1_*` and `dsm2_*` are bit-identical, so it is one set of runs.
* The zip's `dsm2-loop.yml` corners job does not pass `temp=`, yet the results say 125 and -40 C: check the committed workflow is the one that produced them.
