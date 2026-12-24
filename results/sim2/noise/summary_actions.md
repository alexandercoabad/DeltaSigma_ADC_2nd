## real_latch=0 (behavioural comparator, gain 30000)
| corner | T (C) | nfac | sref (uV) | tg_scale | cvcm (pF) | latch | runs | SNDR mean (dB) | min | max | ENOB (mean) | mismatches (sum) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ff | -40 | 2 | 0 | 4 | 50 | tanh | 4 | 85.5 | 83.9 | 87.2 | 13.91 | 0 |
| ss | 125 | 2 | 0 | 4 | 50 | tanh | 4 | 78.7 | 78.1 | 79.3 | 12.79 | 0 |
| tt | 27 | 2 | 0 | 4 | 50 | tanh | 4 | 83.2 | 82.1 | 84.1 | 13.53 | 0 |

SNDR over the 2 kHz band, tone 375 Hz at -6 dBFS, deterministic loop plus the stated noise; nfac = kT/C factor (2 = sampled in both phases), sref = rms reference noise per clock.

## real_latch=1 (StrongARM)
| corner | T (C) | nfac | sref (uV) | tg_scale | cvcm (pF) | latch | runs | SNDR mean (dB) | min | max | ENOB (mean) | mismatches (sum) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ff | -40 | 2 | 0 | 4 | 50 | StrongARM | 4 | 84.5 | 82.9 | 86.6 | 13.75 | 0 |
| ss | 125 | 2 | 0 | 4 | 50 | StrongARM | 4 | 78.9 | 78.2 | 79.9 | 12.82 | 0 |
| tt | 27 | 2 | 0 | 4 | 50 | StrongARM | 4 | 84.1 | 83.6 | 84.7 | 13.68 | 0 |

SNDR over the 2 kHz band, tone 375 Hz at -6 dBFS, deterministic loop plus the stated noise; nfac = kT/C factor (2 = sampled in both phases), sref = rms reference noise per clock.
