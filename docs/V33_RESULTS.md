# 3.3 V thick-oxide loop: results so far (28 December 2026)

Same topology as the 1.8 V differential loop (self-biased inverter OTA, transistor CMFB with 1 MOhm sense resistors, 16x switches, StrongARM latch); only the devices (`g5v0d10v5`, OTA L 2 um, WN 16 / WP 64 um = OTA_SCALE 0.5) and the supply change. Vref 0.3 V, 0.25 V per side (83 % of full scale), tone bin 5, N = 8192, kT/C + 100 uV reference noise, no OTA device noise in the loop, no mismatch. Output = python CIC3 model, median of 16 phases (not compared with the Verilog); in band = strict, Hann, bins 1 to 16. Source files: `dsm2-v33`, `dsm2-v33b`, `dsm2-v33c` artifacts (summary and ALL-RAW).

## Static screen
OTA stage current at ss/-40 C: 144 uA at 2.97 V, gain 207 (the 1.8 V OTA: 1.3 uA at 1.62 V). tt/27 3.3 V: 304 uA, gain 140; tt/125: 291, 111; ss/125 2.97 V: 166, 135; ff/125 3.63 V: 456, 95 (`docs/V33_SCREEN.md`).

## dsm2-v33b (output / in band, dB; Idd; P)
| case | output | in band | Idd (uA) | P (mW) | note |
|---|---|---|---|---|---|
| ss/-40 C, 2.97 V, seed 2 | 88.4 | 85.7 | 634 | 1.88 | |
| ss/-40 C, 2.97 V, seed 3 | 89.2 | 86.1 | 634 | 1.88 | |
| ss/-40 C, 2.7 V | 87.7 | 81.0 | 317 | 0.86 | works |
| ss/-40 C, 2.5 V | **46.5** | 37.3 | 167 | 0.42 | fails |
| ss/-40 C, 2.97 V, OTA_SCALE 0.25 | 88.7 | 83.4 | 389 | 1.16 | half-size OTA |
| tt/27 C, 3.3 V, seed 2 / loose tol. / trapezoidal | 88.1 / 86.0 / 85.4 | 83.7 / 82.7 / 85.6 | 1340 | 4.42 | |
| tt/125 C, 3.3 V, seed 2 | 87.0 | 82.9 | 1284 | 4.24 | seed 3 and OTA_SCALE 0.25 aborted |
| ff/-40 C, 3.63 V, seed 2 / loose / trapezoidal | 88.1 / 84.3 / 81.4 | 84.3 / 82.3 / 82.4 | 2551 | 9.26 | |
| ff/125 C, 3.63 V, OTA_SCALE 0.25 | 86.6 | 80.1 | 1238 | 4.50 | |
HD2 -90 dBc or lower, HD3 -77 to -97 dBc. Schreier FoM (in band) 136 to 146 dB. Two of 15 jobs aborted in the solver; the solver settings change the result by up to 7 dB (ff/-40 C), so the single seeds carry an uncertainty of that order.

## dsm2-v33c (capacitors; output / in band, dB)
| variant | cvcm | loop capacitors | ss/-40 C 2.97 V | tt/125 C 3.3 V |
|---|---|---|---|---|
| A | 10 pF | 3.5 / 10 / 2 / 4 pF | 88.2 / 83.3 | 88.8 / 83.7 |
| B | 5 pF | same | 88.1 / 84.7 | 88.9 / 83.4 |
| C | 10 pF | x0.5 | 88.0 / 84.1 | 88.0 / 82.7 |
| D | 5 pF | x0.5 | 88.3 / 84.2 | 88.1 / 83.6 |
| E | 10 pF | x0.25 (0.875 / 2.5 / 0.5 / 1 pF) | 89.7 / 86.3 | 87.2 / 80.9 |
In this model the loop is not limited by kT/C at these sizes. Not in it: OTA device noise, mismatch (smaller capacitors match worse), parasitics, and whether the MIM array can build a 0.5 pF capacitor with the required ratio.

## What this does and does not show
Shows: with the thick-oxide devices the ss/-40 C starvation is gone (output 85 to 90 dB instead of 54 dB), the loop has about 0.27 V of supply margin below the -10 % corner (2.97 V), the OTA can be halved again (scale 0.25) at ss/-40 C, and the vcm capacitor can be 5 pF.
Does not show (superseded: see the update at the end, `dsm2-v33n` ran): OTA noise in the loop. A static `.noise` of one stage gives 7.7 uV rms over 1 Hz to 2 kHz at ss/-40 C, 2.97 V (9.1 uV at tt/125 C), mostly flicker. The comparison in `V33_PLAN.md` with the 34 uV kT/C and the 100 uV reference noise is between a full-band number and an in-band number: the kT/C of 3.5 pF is about 2 uV and the 100 uV reference noise about 6 uV in the 2 kHz band at OSR 256. At the input of integrator 1 the OTA noise is multiplied by about 1 + Ci/Cs = 3.9 (my estimate), which would limit the SNDR to roughly 75 to 80 dB at 0.25 V per side (about 71 to 76 dB at half scale). That is a hand estimate, not a loop result; `dsm2-v33n` (OTA noise in the loop) is written for it. Also not covered: mismatch (`dsm2-v33m`), level shifters, the area of the pseudo-differential loop in a 2x2 tile (`V33_AREA.md`), the digital interface, layout.

## Update, 28 December: the OTA noise estimate above was too pessimistic

`dsm2-v33n` put the static OTA noise into the loop (`sim/run_dsm2_fd_vn.py`): the output SNDR dropped by 1.7 to 3.3 dB, at up to four times the static noise power, not to 75 to 80 dB; the seed-to-seed spread of the output (about 3 dB) is as large as the effect. The hand estimate through a noise gain of 3.9 is therefore not what the loop does, and I have not found which assumption made it pessimistic (candidates: the 1/f part is partly cancelled by the SC transfer, the noise is sampled once per clock and shaped, the kT/C comparison was between full-band and in-band numbers). See `V33_NOISE_MISMATCH.md`. Also: 0.25 V per side is 0.83 of Vref, not half scale (0.15 V).
