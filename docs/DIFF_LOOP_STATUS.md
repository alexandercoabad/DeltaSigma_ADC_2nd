# Differential loop: where it stands on 27 December 2026

One page for the 2nd-order differential loop with the transistor CMFB (sim/dsm2_fd.py: L 1.0 / W 80 um OTA, 16x switches, Vref 0.3 V, 50 pF on vcm, StrongARM latch, kT/C + 100 uV reference noise, N = 8192, one seed per case unless stated). Details are in the documents named in each line; data are in results/hd2/ (fd4_v1, fd5, fd6, spur, spur2, lvt).

## What works
- **Second harmonic removed.** HD2 -88 to -101 dBc in every differential run with the 20 um CMFB (the 10 um one is too weak) (single-ended: -71 to -78) (`docs/HD2_FINDING.md`, `docs/FD_FINDING.md`).
- **Sense resistor.** 1, 2 and 5 MOhm are indistinguishable within the seed scatter (strict SNDR 83 to 90 dB); 0.5 MOhm also runs (84.6 dB, fd5 rerun) although the static screen predicted a gain loss. Seed scatter at tt/-40 at 5 MOhm is 81.0 to 85.8 dB. Mismatch of Cs by 3 % on the n side: 84.9 dB (86.6 with 1 MOhm).
- **CMFB gate noise.** 10 uV rms: 85.3 dB; 1 mV: 81.2 dB (100 uV and 3 mV not delivered).
- **Lumped mismatch at tt/125 (fd6).** Five draws: 81.7 to 87.1 dB (mean 84.2, std 2.1). Not delivered: the tt/-40 and ss/-40 draws (9 jobs) and six others of the 24.
- **Decimated output.** 81 to 88 dB at tt/125, ss/125, ff/125, tt/-40 up to 83 to 90 % of full scale (`docs/CIC3_OUTPUT_FINDING.md`; python model of the decimator, not compared with the Verilog).

## What does not work yet: ss/-40 at 1.62 V
- The decimated output is 76.5 to 77.1 dB at half scale and 54.0 to 64.7 dB at 83 % of full scale, because of the third harmonic of the tone (HD3 -59 dBc at half scale, -44.6 dBc at 0.25 V). It is outside the 2 kHz band for tones above about 670 Hz and the decimation folds it in. The in-band SNDR (84 to 90 dB) does not show it.
- It grows as the OTA current falls: ss/0 28 uA -69 dBc, ss/-20 17 uA -64, ss/-40 11 uA -59, and ss/-40 at 1.8 V (69 uA) -84.
- Not the header/footer width (240/80: same 11 uA, same HD3). Not low-threshold core devices (worse at every corner, 20 to 45 times the cold current but lower gain). A current-referenced header cannot help at 1.62 V (DC operating point: the stack needs Vgs(NMOS) + Vsg(PMOS) inside the supply).
- Cause of the low current: the static current of one OTA is 1.3 uA at ss/-40 and 1.62 V and 11.5 uA at 1.8 V; the core devices limit it (`docs/OTA_BIAS_DC.md`).

## 12-bit status and the specification
- **Met in simulation** at tt/125, ss/125, ff/125 and tt/-40 at 1.8 V (output 84.8 to 90 dB up to 83 to 90 % of full scale), and at ss/-40 for **VDD of at least 1.74 V** (dsm2-vmin: 81.3 dB at 83 % of full scale, 86.4 dB at 0.15 V; 74 dB is crossed at about 1.71 V).
- **Not met at 1.62 V** at ss/-40 (54 to 65 dB at 83 %, 66.7 dB at 0.15 V), nor at ss/0 (66.6 dB), tt/-40 (68.8 dB) or ss/-20 (60.0 dB) at 0.25 V. ss/125 passes at 1.62 V (87.9 dB).
- **Decision (27 Dec): specify a minimum supply of 1.74 V at low temperature.** The cause is the OTA current (1.3 uA per OTA at ss/-40 and 1.62 V, 9 times more at 1.8 V), which a supply minimum avoids; header width and low-threshold cores did not fix it.
- **Mapped (dsm2-tmin):** 1.62 V works from about 0 C (half scale) and 27 C (83 %); the specification stays 1.74 V "at low temperature". A circuit alternative (a common-source OTA with a current-source load, `docs/CS_OTA_FINDING.md`) was built and simulated at N = 8192: negative, see below.
- Everything is simulation; single seeds; no device noise of the OTA, no device-level mismatch, no layout.

## Runner losses
Jobs that died or were not delivered: fd4 (three), fd5 (three), dsm2-cic (all jobs, twice), fd6 (15 of 24), dsm2-spur (5 of 12). The cause found for the long runs is the memory use of ngspice (every node kept: 9.8 of 15.7 GB at N = 4096); `sim/run_dsm2_fd.py` now saves nine vectors only (`docs/SPUR_FINDING.md`). The three fd5 jobs that died before (0.5 MOhm sense resistor, Cs +3 %, both) completed in the rerun: 84.6, 84.9 and 86.6 dB.

## Other OTA topologies and related work (27 Dec)
- Common-source OTA (PMOS current-source load): decimated output 32 to 75 dB in 28 runs, only ff/-40 passes: negative. Push-pull OTA: 39 to 70 dB, 199 to 353 uA: negative. 5T OTA of tt-vco-adc: static screen only, in-loop run failed for an unfound reason: inconclusive (`docs/OTA5T_SCREEN.md`).
- tt-vco-adc (Z. Zhang, arXiv:2612.18739) is cited in the paper; see `docs/RELATED_WORK.md`.
- **Temperature map at 1.62 V (27 Dec, 12 runs):** 12 bits holds from 0 C (half scale) and at 27 C (83 %); fails for ss at -20 C (73.0/66.4 dB) and -30 C (69.8/57.0 dB). Supply 1.70 V restores -30 C (76.1 dB). See `docs/TMIN_FINDING.md`.

## 3.3 V thick-oxide option (28 Dec, dsm2-v33, `docs/V33_SCREEN.md`)
Decision of 28 Dec: the 1.8 V limitation at low temperature is accepted (minimum supply about 1.74 V, 12 bits from about 0 C at 1.62 V) and the 3.3 V thick-oxide version of the loop is pursued for the cold corner. Simulation, N = 8192, one seed, 8 of 10 jobs complete: ss/-40 C at 2.97 V gives 85.1 to 90.1 dB at the decimated output (1.8 V: 54 dB), the warm corners and tt/-40 86.9 to 89.3 dB. Open: tt/27 C and ff/-40 C (solver stops), device noise, level shifters, whether the shuttle provides 3.3 V, layout, and a power of 1.9 to 7.3 mW.
