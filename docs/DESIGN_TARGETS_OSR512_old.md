# SUPERSEDED (OSR 512, 4 kHz band, 90 to 95 dB aim). Kept for the numbers. Current target: DESIGN_TARGETS.md (OSR 256, 12 bit).

# Design targets from the behavioural study (OSR 512 version)

All numbers are from behavioural models, not circuit simulations. The loop is the 2nd-order 1-bit SC loop of `model/dsm2_behav.py`
(everything normalised to Vref = 0.4 V, -6 dBFS tone at 10 % of the band, median of 3 seeds, Hann FFT). They are ceilings: the first-order
tile of the 1.8 V project lost 5 to 15 dB against its behavioural loop once extracted, and the clock-generator netlist alone moved it by up to 19 dB.

## Working point that gives about 95 dB in the model
| Parameter | Value | Evidence |
|---|---|---|
| Order, quantizer | 2nd order, 1 bit | |
| OSR, clock | 512, 4.096 MHz (8 kS/s out, 4 kHz band) | OSR 128: 83 dB whatever Cs; OSR 256: 90 to 93; OSR 512: 94 to 99 (Cs 2 to 8 pF) |
| Cs | 4 pF single-ended (differential = same noise as single-ended at 2x Cs, same total area) | S1 |
| a1, a2 | 0.35, 0.5. a2 had no effect on SNDR in the model (the comparator sees only the sign of x2). To be confirmed on a schematic. | S2 |
| Integrator limit | at least +-1.0 Vref (a1 = 0.35: 94.8 dB; a1 = 0.5 needs +-1.5 Vref, or falls to 45 dB at +-1.0). +-0.8 fails for both. | S2 |
| OTA DC gain | about 60 for 90 dB, 100 for 96 dB. The standard-cell inverter (gain 18) gives 71 dB. | S3 |
| Usable input | about 0.7 Vref | S2b |
| Reference noise | white, per clock: 50 uV rms 93.3 dB, 100 uV 89.3, 200 uV 83.7 (OSR 512) | S4 |
| Decimator | CIC3, R = 512, 28-bit registers. CIC2 loses about 1 dB at this OSR, CIC3 none, CIC4 gains 0.6 dB. | `model/sweeps/s4.py` |

## OTA settling (ASSUMED OTA: gm 0.5 mS, 36 uA, CL 5 pF, feedback factor 0.7, 45 % of the period for integration)
4.1 MHz: 92.7 dB (ideal OTA 93.1). 8.2 MHz: 68.4 dB. Slewing sets the bias floor (18 uA fails even at gm 0.5 mS); CL of 10 pF collapses it (68.4 dB).
The model said 2 MHz is fine (89.3 dB) while the 1.8 V first-order schematic lost tones above 1.5 MHz, so the model is optimistic or something else limits (clock dead time, comparator).
Excess OTA noise factor 1 / 2 / 4: 94.8 / 93.1 / 90.9 dB.

## Open items (nothing below has been measured)
1. Real OTA output swing, gm, load and bias at 1.8 V (the reused 20/20 um, L 0.5 OTA has gain 117 at TT, 36 uA in the 1.8 V project).
2. Capacitor area: about 18 to 20 pF (about 13,000 to 15,000 um2 at the 1.8 V project's array density) and the tile size.
3. Clock generator timing at 4 MHz.
4. Output format: CIC3 gives a 28-bit word; a Tiny Tapeout tile has 8 digital outputs (see rtl/cic3_adc_out.v).
5. Decimator macro size: not estimated (no synthesis run yet; yosys was not available when this skeleton was made).
