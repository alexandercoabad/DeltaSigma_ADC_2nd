# Rerun of six suspect runs (workflow dsm2-rerun)

A run whose solver stops before the clock record ends is padded, and the padded record gives a false SNDR. Six runs were rerun with relaxed solver settings and a completeness check (cycles reached out of 8322).

| case | earlier SNDR (dB) | new SNDR (dB) | result |
|---|---|---|---|
| Brep (B, tt/27, 8x switches, 80 um, 0.2 V, bin 3) | 10.9 | 83.6 | first attempt stopped at 3693 cycles; the old figure was a padded record |
| F2 (32x switches, ss/-40, 2.048 MHz) | 22.9 | 39.1 | two attempts stopped early; still a real failure |
| D2048_ss40 | 37.8 | 37.8 | complete at once, real |
| E_ss40 | 65.7 | 65.7 | complete at once, real |
| F3 | 38.4 | 38.4 | complete at once, real |
| Fclk1536 | 35.5 | 35.5 | complete at once, real |

Consequences
- The "dead state" of B at exactly 0.2 V (DTESTS_FINDING.md, DSWEEP_FINDING.md, COLD_SWITCH.md) was a solver stop, not a property of 8x switches. B at tt/27 is 83.6 dB. The deterministic "reproduction" of 10.9 dB reproduced the same solver stop.
- The speed limit stands: ss/-40 fails at 2.048 MHz and 1.536 MHz (37.8, 35.5 dB) with complete records. F2 moves from 22.9 to 39.1 dB, so the six fixes now read 36.6 to 39.1 dB, still none helps.
- Not rechecked: every other earlier result. Any run that ended early is padded. Rerun anything that looks like a sudden collapse in a single corner or setting, and check the cycles-reached figure in each result.
