# The bin-1 spur is an analysis artefact: plain-mean removal before the Hann window (26 Dec 2026)

## What was wrong
`run_dsm2.py` (and `diag_metrics.py`, `summarize_gap.py`, `resndr.py`, `lf_probe.py`) removed the plain mean of the bit stream, `b - b.mean()`, and then applied a Hann window. A noise-shaped 1-bit stream has a finite-record edge term: the shaped error sums to a boundary value of order 1 over the record (about 1/N of the mean), so the plain mean differs slightly from the window-weighted mean. After the Hann window that difference is a DC term, and the Hann kernel puts a quarter of it into bin 1. At N = 8192 this is about -72 dBc below a tone at half full scale (about -78 dBc at N = 16384); its size differs from run to run because the edge value is not the same. When the tone is at bin 3 the window M-3..M+3 covers bins 0 to 6 and the spur is counted as signal. At bins 5, 7 and 9 it counts as noise and sets the SNDR.

## Evidence (all from saved bit streams, nothing re-simulated)
* `bin9_tt_27` (working point D, tt/27): plain mean 71.8 dB strict, bin 1 -71.9 dBc. Window-weighted mean 97.3 dB strict (99.1 harness definition), bin 1 -115.4 dBc. Bins 2 to 16 are unchanged at -102 to -123 dBc.
* Older bin-3 runs (4x switches, 20 um OTA, tt/27, `dsm2_tt_M3_c50x4`, `noise/tt_nf0`): bin 1 goes from -77.3 to -111.5 / -119.5 dBc, strict SNDR 74.5 to 77.8 / 78.0 dB. The remainder is real: HD2 at bin 6 (-78 dBc).
* Why every earlier test left it unchanged: skip 128 to 4096, reltol 1e-4 to 1e-5 and step T/400, kT/C noise, 50 to 200 pF on vcm, input 0.10 V, tone bin 3 or 9, OTA width and corner. None of them changes how the mean is removed. The erratic dependence on OTA width and corner (`OTA_FINDING.md`) is the edge value changing from run to run, not the circuit.
* The unwindowed spectrum of the stream is flat at 3.1e-4 with phase 180 deg over bins 1 to 14, the signature of the same edge term.
* A plain numpy 2nd-order loop shows no spur (-144 dBc). That model's bit stream repeats with the tone, so its edge term is zero; its 89 to 104 dB figures say nothing about noise and I should not have used them as a reference.

Not shown: I did not measure the edge value per run, and I did not re-simulate with the patched `run_dsm2.py`.

## Fix (in this commit)
`x = bits - (bits*w).sum()/w.sum()` before the window in all five scripts. `run_dsm2.py` also writes `SNDR_plainmean_dB` (the old definition) so old and new can be compared. Bin 1 is still counted when the tone is elsewhere; only the DC leak is removed. Re-evaluate any saved `*_bits.npy` with `python3 sim/resndr.py DIR` (strict and harness SNDR, bins 1 and 2).

## What this changes
* The 71.9 to 76 dB at tone bins 5, 7 and 9 and the "no simple dependence on OTA width, corner or temperature" in `OTA_FINDING.md`, the bin-9 part of `DSWEEP_FINDING.md`, and the `dsm2-skip`, `dsm2-ota` and `dsm2-numeric` tables: SNDR = -bin 1 is the artefact, so those SNDR values are too low. Re-evaluate them before quoting. The numerical-tolerance question in `dsm2-numeric` is moot.
* The bin-3 numbers (86.9 dB and the corner and noise tables) are flattered by the signal window (it swallows HD2 at bin 6). With the fix the older point is 77.8 dB strict against 84.2 on the harness definition.
* Real limits that remain: HD2 near -81 dBc, which is in band only for tones up to bin 8 (bins 3, 5, 7). That caps their strict SNDR at about 78 to 81 dB. At bin 9 and above HD2 falls out of the 2 kHz band.
* The paper: its limitations sentence about bins 5, 7 and 9 (75.2, 75.4, 71.9 dB) should be replaced by re-evaluated numbers; the 12-bit claim has to be restated from strict SNDR at several bins after the re-evaluation. The corner and noise tables at bin 3 need the same.
