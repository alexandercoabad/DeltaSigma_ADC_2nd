# ss/125 C corner: 50.5 dB against 84.2 dB at tt/27 (analysis of the corner, cvcm and width runs; corrected 24 Dec)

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
