# A common-source OTA with a current-source load for the differential loop (28 Dec 2026)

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

## Transient runs
- 512 clocks (not a result, an aliveness check, cmfb_w 80): alive at ss/-40 and tt/125, out1 and out2 inside 0.15 to 0.95 V, supply current 298 and 302 uA (the CMFB stages at 80 um carry 40 uA each: use cmfb_w 20).
- The N = 8192 runs are in `dsm2-cs` (14 jobs; not yet run on GitHub). One local N = 8192 run (ss/-40, 0.25 V, bin 5, cmfb_w 20) had not finished after 51 minutes of CPU time (the 512-clock run took 2 minutes), so there is no local result.

## Not shown
Everything but the aliveness of the loop. Noise of the stage and of the reference, area, the supply current (about 40 uA per OTA at all times, against 118 uA total at tt/-40 and 808 uA at tt/125 for the inverter loop), CMFB strength with the new stage, HD3 and the output SNDR at any corner.
