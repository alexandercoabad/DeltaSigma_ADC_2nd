# 3.3 V thick-oxide option for the cold-corner problem (28 December 2026)

Idea: the 1.8 V loop fails at ss/-40 C and 1.62 V because the self-biased inverter OTA needs Vgs(N) + Vsg(P) inside the supply (1.3 uA per OTA). With 3.3 V and the g5v0d10v5 devices there should be more headroom. This is a Sky130 test of that idea; it is not an IHP result.

## What was done (lessons rule: short screens before any matrix)
1. **Static screen** (`sim/ota_cs_dc.py ... inv` with `DEVSET=5v0`, one run per corner; OTA L 2 um, W 16/64 um): stage + 1/4 replica supply current, peak gain.

| corner | VDD (V) | current (uA) | peak gain |
|---|---|---|---|
| ss/-40 C | 2.97 | 144 | 207 |
| ss/-40 C | 3.30 | 263 | 173 |
| tt/27 C | 3.30 | 304 | 140 |
| tt/125 C | 3.30 | 291 | 111 |
| ss/125 C | 2.97 | 166 | 135 |
| ff/125 C | 3.63 | 456 | 95 |

   The 1.8 V OTA had 1.3 uA at ss/-40 C, 1.62 V. No starvation at 3.3 V. The static curve alone did not predict the cold HD3 of the 1.8 V loop (-90 dBc static against -59 dBc in the loop), so this is a necessary screen, not proof.
2. **Aliveness** of the differential loop (`run_dsm2_fd.py`, `DEVSET=5v0`, N = 512, noiseless, Vref 0.3 V, 0.15 V per side, tone bin 7): ss/-40 C at 2.97 V and tt/125 C at 3.3 V both run; outputs swing 0.99 and 0.70 of Vref (differential, integrator 2: 0.67 and 0.70), no latch mid-levels, no feedback mismatches. SNDR of a 512-clock run is not meaningful.
3. **Supply current of the loop** (mean, noiseless, N = 512): 634 uA at ss/-40 C 2.97 V, 1285 uA at tt/125 C 3.3 V (about 4.2 mW; the 1.8 V differential loop took 1.08 mA, 1.9 mW, at tt/125 C). OTA_SCALE 0.5 is the default of `amp_core.py`; a smaller OTA was not tried.

## Code change
`sim/common/amp_core.py`: `mos()` now clamps the channel length to the minimum of the device set (`LMIN`, 0.5 um for thick oxide; no change for 01v8 where LMIN = 0.15 um), because the comparator/latch cells use 0.15 and 0.3 um. Nothing else was changed: capacitors, Vref, switch sizes (tg_scale 16 gives 8/24 um), CMFB (cmfb_w 20, 1 MOhm) are those of the 1.8 V loop, so the only changes are devices and supply.

## Results (dsm2-v33, N = 8192, 8 of 10 jobs complete; data in results/hd2/v33/)
Differential loop with the transistor CMFB (cmfb_w 20, 1 MOhm), thick-oxide devices (g5v0d10v5, OTA L 2 um, W 16/64 um), Vref 0.3 V, 50 pF on vcm, kT/C + 100 uV reference noise, one seed. Tone bin 5 (625 Hz) at 0.25 V per side unless stated. Output = python model of the CIC3 (16-bit word, median of 16 phases; not compared with the Verilog). Target 74 dB.
| corner | VDD (V) | tone / amplitude | in-band strict (dB) | output SNDR (dB) | HD2 / HD3 (dBc) | Idd (uA) |
|---|---|---|---|---|---|---|
| ss, -40 C | 2.97 | bin 5, 0.25 V | 85.6 | **90.1** | -97.5 / -87.0 | 634 |
| ss, -40 C | 2.97 | bin 7, 0.25 V | 88.9 | **87.9** | -96.0 / -77.2 | 634 |
| ss, -40 C | 2.97 | bin 5, 0.15 V | 85.3 | 85.4 | -90.2 / -96.8 | 634 |
| ss, -40 C | 2.97 | bin 7, 0.15 V | 86.0 | 85.1 | -92.7 / -89.0 | 634 |
| tt, -40 C | 3.30 | bin 5, 0.25 V | 84.4 | 88.9 | -96.8 / -85.4 | 1420 |
| tt, 125 C | 3.30 | bin 5, 0.25 V | 83.9 | 88.0 | -94.7 / -84.8 | 1284 |
| ss, 125 C | 2.97 | bin 5, 0.25 V | 83.9 | 89.3 | -91.4 / -85.3 | 731 |
| ff, 125 C | 3.63 | bin 5, 0.25 V | 81.4 | 86.9 | -92.1 / -82.3 | 2014 |
| tt, 27 C | 3.30 | bin 5, 0.25 V | aborted (ngspice stopped at clock 2577 to 3723 of 8322 on all three attempts) | | | |
| ff, -40 C | 3.63 | bin 5, 0.25 V | aborted (stopped at clock 1586 to 5717 of 8322 on all attempts) | | | |
Against the 1.8 V inverter loop at the same conditions (output, bin 5, 0.25 V): ss/-40 C 54.0 dB at 1.62 V, 90.1 dB here at 2.97 V; tt/125 87.2 against 88.0; ss/125 87.9 against 89.3; ff/125 84.8 against 86.9.

## What this shows
- The cold failure is gone in this simulation: the ss/-40 C record gives 85 to 90 dB at the decimated output at both tone bins and both amplitudes (the 1.8 V loop: 54 to 65 dB at 83 % of full scale), with HD3 -77 to -97 dBc (1.8 V: -31 to -59 dBc). Every completed run is 11 to 16 dB above the 74 dB line. The third harmonic of the 1.8 V loop at ss/-40 was a low-current effect, and the 3.3 V stage carries 144 uA instead of 1.3 uA.
- The differential swing of integrator 2 is 0.9 to 1.0 Vref at 0.25 V and 0.7 Vref at 0.15 V; no rail clipping (out1 and out2 stay between 1.05 V and 2.32 V in a 2.97 to 3.63 V supply).
- Cost: supply current 634 uA (ss/-40, 2.97 V, about 1.9 mW) to 2014 uA (ff/125, 3.63 V, about 7.3 mW); tt/125 1284 uA (4.2 mW) against 1.08 mA (1.9 mW) for the 1.8 V differential loop. Schreier FoM at ss/-40 (in-band strict 85.6 dB, 2 kHz, 1.88 mW, computed here): about 146 dB, against about 147 dB for the 1.8 V differential loop at tt/125 (see RELATED_WORK.md for the definition).

## Not shown / open
- Two of the ten jobs did not finish: tt/27 C (the nominal corner) and ff/-40 C. The solver stopped on all three attempts, which is a simulator stop, not evidence about the circuit, but those two corners have no result. ff/-40 C is the fast, cold corner.
- One seed, kT/C and a 100 uV reference-noise stand-in only: no OTA device noise (thick-oxide devices have different 1/f noise), no mismatch other than the earlier lumped draws at 1.8 V, no Monte Carlo.
- Whether a 3.3 V analog supply exists on the target shuttle tile is unchecked; level shifters between the 3.3 V analog side and the 1.2/1.8 V digital side (comparator output into the CIC3, clock phases into the switches) are not modelled; the thick-oxide switches and comparator cells were taken from the 1.8 V design with the channel length clamped to 0.5 um (`amp_core.py`), not re-optimised.
- Area and layout of the thick-oxide cells (OTA L 2 um, W 16/64 um): none. The 1.8 V layout cells do not apply.
- Power is 2 to 4 times the 1.8 V loop at the warm corners.
