# Re-evaluation of every saved bit stream (26 Dec 2026)

Made with `python3 sim/reeval_all.py results`. Window-weighted mean removed before the Hann window (`docs/BIN1_FINDING.md`).

Columns: SNDR_json is what the run wrote at the time; plain-mean is the same stream with the old definition; harness counts the tone window M-3..M+3 as signal (what `run_dsm2.py` reports now); strict counts only M-1..M+1 as signal.

What it shows
* **Only 11 streams could be evaluated.** All are N = 8192, tone bin 3, early design points (4x switches, 20 um OTA). The 2048-point diagnostic streams in `results/sim2/actions` and `results/sim2/diag` are too short for the 16-bin band to hold a tone window and are skipped.
* **No saved stream belongs to working point D.** The cold-fix, dtests, dsweep, skip and ota runs are in the tables of `results/sim2/coldfix/` only. They cannot be re-evaluated from this repository; the bit streams are in the Actions artifacts.
* **At tone bin 3 the fix changes nothing in the harness number**, as expected: the tone window already covers bins 0 to 6, so the bin-1 term is counted as signal. The plain-mean and weighted-mean columns agree to 0.1 dB.
* **Strict SNDR is lower than the harness figure by 0.5 to 6.5 dB** (for example tt/27 84.2 against 77.8 dB). The gap is bin 1, bin 2 and HD2 at bin 6, all counted as signal by the harness window. Quote strict at bin 3.
* Bin 1 sits at -87 to -120 dBc after the fix, except ss/125 (-61.0 dBc), far above the artefact level (an old failing run at 50.5 dB, not working point D).

| run | settings | N | tone bin | SNDR_json | plain-mean | harness (weighted) | strict | bin 1 dBc |
|---|---|---|---|---|---|---|---|---|
| sim2/actions/corner_ff_-40 | corner=ff temp=-40.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 | 8192 | 3 | 71.6 | 71.6 | 71.6 | 71.1 | -87.2 |
| sim2/actions/corner_ss_125 | corner=ss temp=125.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 | 8192 | 3 | 50.5 | 50.5 | 50.5 | 49.2 | -61.0 |
| sim2/actions/corner_tt_27 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 | 8192 | 3 | 84.2 | 84.2 | 84.2 | 77.8 | -111.5 |
| sim2/dsm2_tt_M3 | corner=tt temp=27.0 fclk=1024000.0 | 8192 | 3 | 53.5 | 53.5 | 53.5 | 50.0 | -102.6 |
| sim2/dsm2_tt_M3_c50x4 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 | 8192 | 3 | 84.2 | 84.2 | 84.2 | 77.8 | -111.5 |
| sim2/noise/tt_nf0 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 | 8192 | 3 | 84.5 | 84.5 | 84.5 | 78.0 | -119.5 |
| sim2/noise/tt_nf2_s1 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 nfac=2.0 seed=1.0 | 8192 | 3 | 83.3 | 83.3 | 83.3 | 77.9 | -109.1 |
| sim2/noise/tt_nf2_s2 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 nfac=2.0 seed=2.0 | 8192 | 3 | 84.1 | 84.1 | 84.1 | 77.9 | -105.9 |
| sim2/noise/tt_nf2_s3 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 nfac=2.0 seed=3.0 | 8192 | 3 | 82.1 | 82.1 | 82.1 | 77.3 | -107.7 |
| sim2/noise/tt_nf2_sr100_s1 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 nfac=2.0 seed=1.0 | 8192 | 3 | 82.9 | 82.9 | 82.9 | 77.6 | -112.9 |
| sim2/noise/tt_nf4_s1 | corner=tt temp=27.0 tg_scale=4.0 cvcm=5e-11 fclk=1024000.0 nfac=4.0 seed=1.0 | 8192 | 3 | 84.1 | 84.1 | 84.1 | 78.3 | -107.0 |

11 bit streams.
