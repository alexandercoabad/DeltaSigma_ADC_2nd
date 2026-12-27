# Plan to finish the 12-bit ADC on the 3.3 V thick-oxide loop (28 Dec 2026)

Rule (docs/LESSONS_TIME.md): screen first, one change per run, worst corner first, expected result written down. dsm2-v33 already gave the screen: 8 of 10 jobs, ss/-40 C 2.97 V at 85 to 90 dB output.

## Checked today (no workflow needed)
- **Shuttle supply.** The Tiny Tapeout analog spec page (tinytapeout.com/specs/analog/, retrieved by search 28 Dec) lists VAPWR as a "3.3V analog supply rail (optional, requires a different template)": use the `tt_analog_*_3v3.def` templates and set `uses_3v3: true` in `info.yaml`; the table shows the _3v3 templates for the SKY (sky130A) shuttle and none for IHP. Not stated there: the tolerance of the rail, the current limit, whether it is a regulated or an external supply. Check with the shuttle documentation before sizing the power budget.
- **OTA noise, static estimate** (`sim/v33_noise.py`, ngspice .noise, one self-biased 3.3 V stage, ss/-40 C 2.97 V): 287 nV/rtHz at 100 Hz, 103 at 1 kHz, 37 at 10 kHz, 13.7 at 100 kHz, 5.8 at 1 MHz; 7.7 uV rms over 1 Hz to 2 kHz, 12.4 uV over 1 Hz to 512 kHz (tt/125 C 3.3 V: 9.1 and 14.6 uV). The 100 uV reference-noise stand-in and the kT/C of the 3.5 pF sampling capacitor (34 uV) are larger. This is a one-stage static number: no sampling or folding, no CMFB, no switches. It suggests OTA device noise is not the first limit; it is not a loop result.

## Wave 1: workflow dsm2-v33b (15 jobs + 1 noise job)
| group | jobs | question | passes if |
|---|---|---|---|
| R | tt/27 and ff/-40, 3 variants each (seed 2; looser solver tolerances; trapezoidal) | do the two missing corners finish, and what do they give? | at least one variant of each completes and is above 74 dB; a looser-tolerance result is flagged as less trustworthy |
| S | seeds 2 and 3 at ss/-40 2.97 V and tt/125 3.3 V | seed scatter | within about 3 dB of seed 1 (90.1 and 88.0 dB) |
| V | ss/-40 at 2.7 V and 2.5 V | supply margin of the thick-oxide loop | the 74 dB line is crossed below 2.97 V; tells the minimum VDD to specify |
| P | OTA_SCALE 0.25 at ss/-40, tt/125, ff/125 | power: half-width OTA | output stays above 74 dB with lower Idd (634 / 1284 / 2014 uA at scale 0.5) |
The collect job prints output SNDR, in-band strict SNDR, HD2/HD3, supply current, power (mW) and Schreier FoM per run.

## Wave 2 (after wave 1; written once its results are in)
1. Final corner matrix at the chosen OTA scale and supply: ss/tt/ff x -40/27/125 C at 0.25 V, bin 5, plus bin 7 and 0.15 V at ss/-40.
2. Mismatch: Cs and OTA lumped draws at ss/-40 and tt/125 (mm_cs, mm_ota, mm_vref as in the 1.8 V study), 5 draws.
3. Decimator check: the bit streams through the actual CIC3 RTL (the output SNDR so far uses a python model).
4. Only then: layout of the thick-oxide cells, level shifters (comparator output to the digital CIC3; clock phases to the 3.3 V switches), and a power budget against the shuttle rail.

## Not planned yet
Real OTA device noise inside the loop (needs a noise stand-in or a periodic-noise analysis); parasitic-extracted simulation; silicon.
