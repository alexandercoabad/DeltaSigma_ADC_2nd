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

**Not yet proven:** that the switches are the cause in the loop (workflow `dsm2-coldsw`: ideal switches should recover the cold corners). Candidate fixes in that workflow: 8x and 16x width (Ron scales 1/W, so ss/-40 at 16x is still about 32 kohm in the hole), Vref 0.3 V with 8x, and a gate boost (test only). If width is not enough, the real fix is a switch whose gate-source voltage does not collapse at mid-supply: a bootstrapped sampling switch, or boosted gate drive, or a different signal range (references and signals kept below about 0.8 V).
