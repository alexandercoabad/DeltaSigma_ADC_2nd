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

## 12-bit status
Met in simulation at tt/125, ss/125, ff/125 and tt/-40 (output 84.8 to 90 dB up to 83 to 90 % of full scale). **Not met at ss/-40 (1.62 V)**: 3 dB of margin at half scale, a 9 to 20 dB shortfall at 83 % of full scale. Options left: a minimum supply at low temperature (`dsm2-vmin`), a smaller input amplitude at cold, or a different OTA topology. The first different topology tried (common-source NMOS with a PMOS current-source load, below) did NOT work. Everything is simulation; single seeds; no device noise of the OTA, no device-level mismatch, no layout.

## Runner losses
Jobs that died or were not delivered: fd4 (three), fd5 (three), dsm2-cic (all jobs, twice), fd6 (15 of 24), dsm2-spur (5 of 12). The cause found for the long runs is the memory use of ngspice (every node kept: 9.8 of 15.7 GB at N = 4096); `sim/run_dsm2_fd.py` now saves nine vectors only (`docs/SPUR_FINDING.md`). The three fd5 jobs that died before (0.5 MOhm sense resistor, Cs +3 %, both) completed in the rerun: 84.6, 84.9 and 86.6 dB.

## Common-source OTA with a mirror-set current (27 Dec): tried, negative
`docs/CS_OTA_FINDING.md`, `docs/CS_OTA_REFERENCE.md`, data in results/hd2/cs and cs3. The stage current is constant (180 to 201 uA over all corners, ideal sink; 153 to 251 uA with a 230 kOhm resistor reference), but the decimated output is 32 to 72 dB in all 14 N = 8192 runs (inverter loop at the warm corners: 81 to 88 dB). At the warm corners the common mode of integrator 2 falls to the low rail (out2 about 0.4 V below vcm at tt/125) and the swing clips; at ss/-40 the common mode holds but HD3 is -31 dBc and gets worse with more current (20/40/80 uA: -41/-31/-23 dBc). Cause not tested. The real 230 kOhm resistor reference (dsm2-cs2, N = 8192) gave the same results (output 43.9 to 74.5 dB; only ff/-40 passes, 74.5 dB), so the reference is not the cause. **This configuration is closed.** Next: the push-pull stage with mirror-set current (`docs/PP_OTA.md`, workflow `dsm2-pp`). The inverter loop stays the reference design, with ss/-40 at 1.62 V still failing.
