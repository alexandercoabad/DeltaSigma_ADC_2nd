# Cold corners: the transmission-gate hole (25 Dec)

Observed: tt/-40 57.1 dB, ss/-40 36.2 dB (`docs/GAP_FINDING.md`). That note blamed OTA settling because halving the clock recovered tt/-40 (84.6 dB). Two tests do not support it:

* **`dsm2-cold`:** a wider OTA (2x and 4x the current: 13 -> 25 -> 48 uA at tt/-40) gave 57.1 -> 58.1 -> 59.3 dB; ss/-40 36.2 -> 40.6 -> 41.2 dB (Vref 0.3 V: 49.6, 50.6). At 27 C and 125 C the wider OTA changes nothing (82.6 to 83.2 dB; ss/125 with Vref 0.3 V 83.2 / 82.7). More OTA current does not fix cold, so OTA settling is not the limit.
* **Latch (DC-input test of the StrongARM):** decides in 7 ns (tt/-40) and 16 to 18 ns (ss/-40) against 100 ns of window (2 ns at tt/27). Not the cause.

**Evidence for the switches** (`sim/tg_ron.py`, 4x width, nfet 2 / pfet 6 um, enable 1.8 V): the on-resistance has a hole at mid-supply, where the nfet (gate-source 1.8 V minus the input) and the pfet (input minus 0) are both weak:

| Ron (kohm) at vin = | 0.6 | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 |
|---|---|---|---|---|---|---|
| tt / 27 C | 0.8 | 1.9 | 3.8 | 4.0 | 2.2 | 1.4 |
| ss / 125 C | 1.2 | 2.4 | 3.2 | 2.9 | 2.0 | 1.5 |
| ff / -40 C | 0.5 | 1.2 | 3.1 | 4.7 | 2.1 | 1.2 |
| tt / -40 C | 0.6 | 2.1 | 8.4 | 21.0 | 5.3 | 2.1 |
| ss / -40 C | 0.9 | 4.1 | 25.6 | 127.4 | 22.4 | 4.7 |

This explains every cold observation: ff/-40 is fine (Ron stays below 5 kohm); the hole sits where the loop operates (DAC high level vcm + Vref = 1.06 V, input and first-stage output up to 1.1 to 1.2 V); with the 3.5 pF first stage tau is about 150 ns at tt/-40 and about 1 us at ss/-40 against a 430 ns window; halving the clock helps tt/-40 but not ss/-40 (42.6 dB); Vref 0.3 V (DAC high 0.96 V) helps a little (63.8 / 49.6 dB). The earlier switch-width sweep covered tt/27, ss/125 and ff/-40 only, so it could not see this.

## Results (25 Dec): `dsm2-coldsw` and `dsm2-sscold`

All noiseless, StrongARM latch, 50 pF on vcm, N = 8192.

| Case | tt/-40 | ss/-40 |
|---|---|---|
| 4x switches, 20 um OTA (baseline) | 57.1 | 36.2 |
| 8x switches | 69.1 | 29.9 |
| 16x switches | 72.7 | 32.2 |
| ideal 1 kohm switches | 74.9 | 34.1 |
| 8x, Vref 0.3 V, input 0.15 V | 73.1 | 42.2 |
| 4x, gate boost +0.4 V (test only) | 69.1 | 31.0 |
| **16x switches + 80 um OTA** | **86.2** | **60.0** |
| 16x switches + 80 um OTA, header 240 / footer 80 um | | 59.7 |
| 16x, 20 um OTA, 0.512 MHz | 85.9 | 69.6 |
| 16x, 20 um OTA, 0.512 MHz, input 0.1 V | | 63.3 |
| 16x, 20 um OTA, input 0.1 V | | 27.3 |

Regression with 16x switches and the 20 um OTA: tt/27 87.3 dB, ss/125 79.3 dB (4x: 85.0, 80.0).

**Reading.**

1. The cold failure needs both fixes. Wider switches alone lift tt/-40 from 57 to 73 dB but not ss/-40; a wider OTA alone (`dsm2-cold`) did nothing, because the switches were the bottleneck. Together (16x switches, 80 um OTA) tt/-40 reaches 86.2 dB (tt/27 is 87.3) and ss/-40 60.0 dB. The earlier statement that more OTA current does not help was true only with 4x switches.
2. At ss/-40 with the 20 um OTA the first integrator leaves the supply range: out1 reaches -0.36 V and sits within 0.15 V of ground in 14.5 % of the cycles (out2 27 %). With the 80 um OTA out1 stays between 0.11 and 1.10 V with no clipping. So the 20 um OTA at 7 uA is too weak to drive the larger switches and caps in the cold, and the loop is lost, not just noisy.
3. A smaller input (0.1 V) does not help (27.3 dB), so this is not a signal-swing limit. Halving the clock does (69.6 dB), so it is speed.
4. Header and footer size (240 / 80 um instead of 60 / 20) made no difference (59.7 vs 60.0). They do not limit the current.
5. The gate boost gave no more than width did and is not needed.
6. ss/-40 at 60.0 dB is still below the 74 dB target. Not yet tried: a wider OTA than 80 um, 80 um at 0.512 MHz, Vref 0.3 V on top.
7. Cost: OTA current scales with width, so 80 um is about 4x the present supply current of both OTAs (the 86 uA DC figure at ss/125 becomes about 350 uA per OTA). Area and the hot-corner results at 80 um and 16x (tt/125, ss/125, ff, tt/27) have not been run.
8. The tt/27 regression and the ss/125 result at 16x switches are fine, but the 16x switch layout and the clock-generator drive of the larger gates have not been drawn or re-timed.

Not proven: whether ss/-40 can reach 74 dB with a wider OTA or a slower clock, and how the 80 um OTA behaves at the hot corners. Whether ss/-40 belongs in the spec is a decision for the designer.

## Working point D (`dsm2-coldfix`, `dsm2-noise-d`, 25 Dec)

D = 16x switches, OTA core 80 um (both OTAs and the replica), Vref 0.3 V, input 0.15 V, 50 pF on vcm, StrongARM latch. It closes the open point 6 above: the lower Vref finishes what width and OTA drive start.

| SNDR (dB) | tt/27 | tt/125 | ss/125 | ff/-40 | tt/-40 | ss/-40 |
|---|---|---|---|---|---|---|
| noiseless | 86.9 | 81.8 | 83.4 | 88.4 | 91.4 | 83.6 |
| kT/C noise, mean of 4 seeds | 85.7 | 81.3 | 82.7 | 87.7 | 88.1 | 82.7 |
| kT/C noise, worst seed | 84.2 | 80.3 | 82.2 | 86.3 | 86.5 | 81.7 |

The worst single run is 80.3 dB (tt/125), 6.3 dB above the 74 dB target. Not covered: reference noise, 2.048 MHz, device noise, layout, total supply current (`dsm2-dtests`). One run of 8x switches with the 80 um core read 10.9 dB at tt/27; it was a solver stop (the record was padded) and the rerun gives 83.6 dB (`RERUN_FINDING.md`). The corner tables above are at tone bin 3 on the harness definition; see `BIN1_FINDING.md` for strict values.
