# Cold-corner fix: wide switches + wide OTA core + lower Vref (Actions `dsm2-coldfix`, 25 Dec, N = 8192, StrongARM latch, 50 pF on vcm, noiseless)

Table: `results/sim2/coldfix/summary_coldfix.md`. Variants: A = 16x switches, OTA core 80 um; B = 8x, 80 um; C = 16x, 40 um; D = A with Vref 0.3 V and input 0.15 V.

| SNDR (dB) | tt/27 | tt/125 | ss/125 | ff/-40 | tt/-40 | ss/-40 |
|---|---|---|---|---|---|---|
| earlier base (4x, 20 um, Vref 0.4) | 85.0 | 77.9 | 80.0 | 83.1 | 57.1 | 36.2 |
| A 16x / 80 um | 83.8 | 77.6 | 79.3 | 85.8 | 86.2 | 60.0 |
| B 8x / 80 um | **10.9** | 77.5 | 79.2 | 85.5 | 87.4 | 49.3 |
| C 16x / 40 um | 83.4 | 77.2 | 79.1 | 87.2 | 86.2 | **35.5** |
| **D 16x / 80 um / Vref 0.3 V** | **86.9** | **81.8** | **83.4** | 88.4 | **91.4** | **83.6** |

* **D is the best variant at every corner: 81.8 to 91.4 dB over the six, all above the 74 dB (12-bit) target; ss/-40 recovers from 36 to 83.6 dB.** Wide switches and a wide OTA core are both needed for cold (A recovers tt/-40 but not ss/-40; C fails at ss/-40, out1 swing 1.68 Vref), and Vref 0.3 V is what takes ss/-40 from 60 to 83.6 dB and the hot corners to 81.8 / 83.4 dB.
* **B tt/27 = 10.9 dB (HD2 -9.8 dBc, floor -4 dBc) is a lost loop**, not a degradation, with 0 mismatches. It is a single run and unexplained (the same B at the other five corners is fine). Rerun it and look at its waveform before treating 8x switches as usable; it may also be a start-up or idle-state problem that other variants could meet.
* **Cost: OTA supply current (one OTA, `ota_gain.py`):** 20 um core (earlier): tt/27 45, tt/125 112, tt/-40 13 uA. 40 um: 87 / 206 / 25 uA. **80 um: 157 / 348 / 48 uA (ss/125 276, ss/-40 28)**, i.e. 3.5x at tt/27 and 3.1x at 125 C. The loop has two OTAs and the replica, so the total is larger; not measured here.
* 16x switches (nfet 8 um, pfet 24 um per transmission gate) add area and charge injection; D's 86.9 at tt/27 shows no loss.
* Not yet: noise with D (Vref 0.3 V costs 2.5 dB of signal power against kT/C; earlier noise cost at Vref 0.4 was about 1 dB), the 2.048 MHz point, layout, and a rerun of the B tt/27 failure. All single runs.
