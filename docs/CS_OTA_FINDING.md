# A common-source OTA with a current-source load for the differential loop (27-28 Dec 2026)

**Result: negative.** The stage current is now constant (180 to 200 uA at every corner) but the decimated output is 32 to 72 dB in all 14 N = 8192 runs, below the inverter loop's 81 to 88 dB at the warm corners and still below 74 dB at ss/-40. This stage is not the fix. See 'Results' below. **Closed 27 Dec: this configuration is dropped; work continues with the push-pull stage (`docs/PP_OTA.md`).** The real resistor reference (dsm2-cs2, N = 8192) gave the same results as the ideal sink (`docs/CS_OTA_REFERENCE.md`), so the reference is not the cause.

## Why
The self-biased inverter needs Vgs(N) + Vsg(P) of its current inside the supply, so at ss/-40 and 1.62 V one OTA carries 1.3 uA (`docs/OTA_BIAS_DC.md`) and the loop has a third harmonic (`docs/CIC3_OUTPUT_FINDING.md`). dsm2-vmin showed the inverter loop works at ss/-40 only above about 1.71 V for 83 % of full scale (output SNDR at 0.25 V per side: 61.5 dB at 1.66 V, 71.9 at 1.70, 81.3 at 1.74, 86.7 at 1.80). Header width and low-threshold cores did not help. A topology whose current does not depend on the two thresholds is the remaining circuit-level option.

## What was built (sim/dsm2_fd.py, option `ota_cs`)
- Stage: NMOS driver (W = OTA_WN, L = OTA_L, gate = summing node, source on ground) loaded by a PMOS current source (W = `cs_wp`, L = `cs_l`, gate on a bias node `vbp`). Stack: Vds(N) + Vsd(P).
- Bias: a diode-connected PMOS (1/8 of the load) fed by an IDEAL reference current sink (`ota_cs`/8): the current of a stage is `ota_cs` amperes at every corner. A real reference (area, noise, supply sensitivity) is not modelled.
- vcm replica: the same stage at 1/4 size with the NMOS diode-connected, same current density. The common-mode feedback stages (same design) replace the CMFB inverters; `cmfb_w` scales their current.
- The enable header and footer of the old OTA are dropped.
- Self-biasing by the 10 GOhm leak, the vcm capacitor, the switches, the latch and the CMFB structure are unchanged.

## Static check (sim/ota_cs_dc.py; ngspice DC; one stage, 40 uA, NMOS 80/1.0, PMOS 40/1.0)
| corner | supply current (stage + 1/4 replica + bias) | vcm | peak gain | gain at out - vcm = -0.3 / +0.3 V |
|---|---|---|---|---|
| ss/-40, 1.62 V | 50.1 uA | 0.746 V | 104 | 82 / 104 |
| ss/125, 1.62 V | 51.9 | 0.663 | 89 | 54 / 88 |
| tt/125, 1.8 V | 50.3 | 0.633 | 92 | 50 / 91 |
| tt/-40, 1.8 V | 48.5 | 0.719 | 105 | 78 / 105 |
| ff/125, 1.98 V | 49.3 | 0.604 | 94 | 45 / 90 |
| ff/-40, 1.98 V | 47.0 | 0.692 | 105 | 73 / 103 |
The current is constant to within 10 % over the six corners (the inverter OTA: 1.3 to 326 uA). The gain is 89 to 105, a little lower than the inverter at ss/-40 (135, at 1.3 uA) and similar at warm corners. Gain falls toward the low output end (45 to 82 at out - vcm = -0.3 V).
The static curve is NOT a good predictor of HD3 in this loop: the behavioural loop (bm_static) with the inverter's ss/-40 curve gives HD3 -90 dBc at 0.15 V, against -59 dBc in the transistor loop, so the third harmonic of the inverter loop at ss/-40 is a dynamic (settling at 1 uA) effect and cannot be checked by a DC curve. Only the transient loops can say whether the new stage helps.

## Results (dsm2-cs, N = 8192, ideal current sink; 14 jobs run on GitHub; data in results/hd2/cs/)
Tone bin 5, 0.25 V per side (83 % of full scale) unless stated, cm_rs 1 MOhm, cmfb_w 20 um, kT/C + 100 uV reference noise, one seed. Output = decimated, 16 bit, median of 16 phases.
| run | in-band strict SNDR (dB) | output SNDR (dB) | HD2 (dBc) | HD3 (dBc) | Idd (uA) |
|---|---|---|---|---|---|
| ff/-40 | 64.4 | 71.9 | -78.1 | -65.2 | 180 |
| tt/-40 | 63.7 | 67.4 | -71.2 | -65.5 | 186 |
| tt/27 | 61.1 | 68.4 | -78.9 | -61.4 | 190 |
| ff/125 | 61.2 | 66.2 | -69.6 | -62.5 | 192 |
| tt/125 | 58.0 | 64.3 | -69.1 | -58.8 | 195 |
| ss/125 | 54.1 | 62.6 | -75.7 | -54.2 | 201 |
| ss/0 | 44.1 | 53.3 | -102.6 | -44.1 | 194 |
| ss/-20 | 34.3 | 43.5 | -97.1 | -34.3 | 193 |
| ss/-40 | 31.1 | 40.3 | -92.2 | -31.1 | 192 |
| ss/-40, 0.15 V | 58.4 | 67.4 | -90.6 | -58.4 | 192 |
| ss/-40, 0.28 V | 25.1 | 34.3 | -92.4 | -25.1 | 192 |
| ss/-40, bin 7 | 84.8 | 51.3 | -87.7 | -31.2 | 192 |
| ss/-40, 20 uA | 41.3 | 50.5 | -96.6 | -41.3 | 92 |
| ss/-40, 80 uA | 23.1 | 32.3 | -91.3 | -23.1 | 396 |
Inverter-OTA reference (same tone and amplitude, dsm2-lvt base): tt/125 87.2, tt/-40 87.6, ss/125 87.9, ff/125 84.8, ss/-40 54.0 dB output.

## What the runs show
1. The current is constant: 180 to 201 uA at every corner (the inverter loop: 118 uA at tt/-40, 808 uA at tt/125). That part of the idea worked.
2. Warm corners (everything except ss/-40 to ss/0): the COMMON MODE of integrator 2 is not held. tt/125: out2 averages 0.11 to 0.18 V against vcm 0.545 V and is below 0.15 V for 39 % of the samples (out1: 0.30 to 0.39 V, 6 % low). ff/-40: out2 0.15 to 0.34 V against vcm 0.625 V, 32 % low. The differential swing of both integrators is about 2 Vref (ss/-40: 1.0 to 1.2), and the output clips at ground. The CMFB is built from the same stage and does not restore the common mode. Observation; the cause (probably the one-sided transfer of a current-source-loaded stage: gain collapses toward the low output end, see the static table) was NOT tested.
3. ss/-40 and ss/-20: the common mode is held (out2 0.70 V against vcm 0.67 V, no rail) but the third harmonic is -31 and -34 dBc, worse than the inverter loop at the same point (-44.6 dBc at 0.25 V, `CIC3_OUTPUT_FINDING.md`). The in-band number hides it: HD3 of bin 5 is bin 15, inside the 16-bin band at bin 5 (strict SNDR = HD3 in these rows); with the tone at bin 7 the in-band SNDR is 84.8 dB and the decimated output 51.3 dB.
4. More current makes ss/-40 WORSE: 20 uA -41 dBc, 40 uA -31, 80 uA -23 dBc. A settling limit would improve with current; this does not. The static curve did not predict it either (the behavioural loop with the DC curve was not run for the cs stage).
5. Smaller input helps: 0.15 V gives -58 dBc (output 67.4 dB), 0.28 V gives -25 dBc.

## Quick transient check (dsm2-cs3: N = 1024, no noise, ideal sink and 230 kOhm resistor reference, 5 corners; results/hd2/cs3/)
N = 1024 includes the start-up and is a screen only; the in-band SNDR column is not comparable with N = 8192. All 10 runs are alive. out1 and out2 go below ground (-0.05 to -0.31 V) at tt/27, tt/125, ss/125, ff/125 with either reference; at ss/-40 they stay at 0.30 to 1.14 V. Supply current: ideal 190 to 201 uA, resistor 153 (ss/-40) to 251 (ff/125) uA. HD3 is -31 to -35 dBc in all ten runs. The resistor reference changes the loop little; the N = 8192 run with it (`dsm2-cs2`) came later and agrees with the ideal sink (`dsm2-cs2` was run later: same results at N = 8192, see `CS_OTA_REFERENCE.md`).

## Not shown
Why the common mode is lost at warm corners (no test of a stronger CMFB or of a different replica for this stage). Why more current worsens HD3 at ss/-40. Noise of the stage and of any reference, area, mismatch. Static-curve gains in this file (89 to 105) and in `CS_OTA_REFERENCE.md` (136 to 173) disagree for nominal sizes; the run conditions of the first table were not recorded.

## Next
The push-pull stage with a mirror-set current (`docs/PP_OTA.md`, workflow `dsm2-pp`). Fallback: the inverter OTA with a higher minimum supply at cold (`dsm2-vmin`: about 1.71 V for 83 % of full scale at ss/-40).
