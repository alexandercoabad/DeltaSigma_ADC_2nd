# Why SS/125 is below TT, and the cold corners (Actions `dsm2-gap`, `dsm2-gapfix`, 25 Dec, N = 8192, StrongARM latch, 4x switches, 50 pF on vcm, noiseless)

Tables: `results/sim2/gap/summary_gap.md`, `summary_gapfix.md`.

## Process x temperature (Vref 0.4 V, 1.024 MHz)

| SNDR (dB) | -40 C | 27 C | 125 C |
|---|---|---|---|
| tt | 57.1 | 85.0 | 77.9 |
| ss | 36.2 | 81.4 | 80.0 |

OTA gain at the operating point / supply current: tt 127 / 12.7 uA (-40), 116 / 45 (27), 89 / 112 (125); ss 138 / 7.2, 126 / 31, 98 / 86.

* **The 5 dB gap between ss/125 and tt/27 is mostly temperature.** ss/27 is 3.6 dB below tt/27 (process); tt/125 is 7.1 dB below tt/27 (temperature) and 2.1 dB *below* ss/125. HD2 rises with temperature (tt: -80 -> -71 dBc).
* The OTA gain is not the cause (the gain at tt/125 is lower than at ss/125 and the behavioural model puts 89 to 98 within 2 dB).
* **Cold is a separate, larger problem.** The self-biased OTA's current falls from 45 uA (tt/27) to 13 uA (tt/-40) and 7 uA (ss/-40): output swing reaches 1.3 to 1.5 Vref and the SNDR falls to 57 and 36 dB. ff/-40 is fine (83 dB) because fast devices keep their current.

## Candidate fixes (`dsm2-gapfix`)

| SNDR (dB) | base | Vref 0.3 V, in 0.15 V (v03) | 0.512 MHz clock (slow) | v03 + slow |
|---|---|---|---|---|
| tt/125 | 77.9 | **81.6** | 77.5 | 81.6 |
| ss/125 | 80.0 | **82.9** | 79.6 | 82.7 |
| tt/-40 | 57.1 | 59.7 | **84.6** | 77.4 |
| ss/-40 | 36.2 | 46.5 | 42.6 | 54.9 |

* **Hot: Vref 0.3 V closes most of the gap** (tt/125 +3.7 dB, ss/125 +2.9 dB; corner spread tt/27 to ss/125 now 85.0 vs 82.9, and tt/125 81.6). Halving the clock does nothing at 125 C, so the hot loss is not settling.
* **Cold: halving the clock recovers tt/-40 from 57.1 to 84.6 dB, so the cold failure is OTA settling** (the OTA runs on 13 uA). Vref does not help there. At 1.024 MHz the loop does not work at tt/-40 as built.
* ss/-40 stays poor even at 0.512 MHz (42.6 dB, 7 uA): this is the extreme corner (slow devices and cold) and the OTA needs more current there.
* v03 + slow at tt/-40 (77.4) is below slow alone (84.6): single noiseless runs of a chaotic loop; treat differences of a few dB as the run-to-run spread.
* Single runs; nothing here includes noise (Vref 0.3 V costs 2.5 dB of signal power against kT/C and OTA noise, see `docs/SWING.md`).

## What this means
* Use Vref 0.3 V / input 0.15 V for the hot corner.
* The cold corner needs a design change, not a tweak: more OTA current at low temperature (a wider core or a bias that does not collapse when cold), or a slower clock. Not done.
