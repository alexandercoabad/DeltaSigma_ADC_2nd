# Bin-1 spur against OTA width, corner and temperature (Actions `dsm2-ota`, 25 Dec; D at tone bin 9, N = 8192, skip 128, StrongARM latch, noiseless unless noted)

> **Superseded on 26 Dec.** Every SNDR and bin-1 figure below uses the plain-mean definition. Bin 1 was an analysis artefact (`BIN1_FINDING.md`), not an OTA, corner or temperature effect, so the conclusions "bin 1 alone sets the SNDR" and "no simple dependence on OTA width" describe the artefact, which changed from run to run. The table is kept as the record of what was measured, not as a result. The only re-evaluation done is on the saved tt/27 bin-9 stream (97.3 dB strict); the other cells have not been re-evaluated, so none should be quoted. Fix: subtract the window-weighted mean (`sim/resndr.py`).

Tables: `results/sim2/coldfix/summary_ota.md`, `summary_skip.md`. Strict SNDR = only the tone's three bins are signal.

| SNDR strict (dB), bin 1 (dBc) | tt/27 | tt/125 | ss/125 | ff/-40 | tt/-40 | ss/-40 |
|---|---|---|---|---|---|---|
| core 80 um | 71.8 (-71.8) | 87.2 (-87.6) | | | | 75.6 (-75.9) |
| core 100 um | 85.3 (-85.6) | | | | | |
| core 120 um | 72.4 (-72.4) | | 80.8 (-80.9) | | | 70.2 (-70.2) |
| core 160 um | **94.0** (-99) | 75.7 (-75.7) | 81.8 (-81.9) | 75.5 (-75.5) | 80.8 (-80.9) | 72.5 (-72.5) |
| 160 um + kT/C noise | 90.0 (-104.4) | | 82.4 (-83.0) | | | |

* **Bin 1 alone sets the SNDR in nearly every run** (SNDR = minus the bin-1 level in dBc), at 70 to 104 dBc below the tone.
* **No simple dependence.** 160 um is not better than 80 um everywhere: tt/125 87.2 (80 um) against 75.7 (160 um); at tt/27 100 um is good (85.3), 120 um is not (72.4), 160 um is best (94.0). So the OTA width is not the fix, and the 94.7 dB at tt/27 / 160 um is not a result that carries to the other corners.
* Earlier controls (`dsm2-bin1`): kT/C noise, 200 pF on vcm, 0.10 V input (same absolute level, about -77 dB re full scale), start-up skip (71.9 / 76.7 / 71.8 / 76.5 dB for skip 128 / 1024 / 2048 / 4096) and tone bin 3 or 9 leave it where it is; with N = 16384 the lowest bin is -85 dBc.
* Tone bins 5 and 7 at 160 um: 81.4 dB, set by HD2 (-81.9 dBc; HD2 is in band for those tones), not by bin 1 (-99 / -100 dBc).
* The segment-mean columns of `lf_probe` show the tone aliasing, not a drift: eight 1024-clock segments of a bin-9 tone at 0.5 full scale give means of about +-0.054, as printed.
* Level: -77 dB re full scale is about 40 uV of the 0.3 V reference, comparable with the transient tolerance used (gear, reltol 1e-4). The planned `dsm2-numeric` test is no longer needed to explain bin 1; the artefact explains it.
