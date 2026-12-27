# Related open-source work found on 27 Dec 2026 (read, not re-run)

Found by a short web search and two repositories the author supplied. The numbers of the other designs are quoted from their own README, datasheet and verification file; none was reproduced here. The search was thin (titles only); this is NOT a survey and does not establish that nothing else exists.

## tt-vco-adc (`tt_um_arcadia1_vco_adc`, Tiny Tapeout SKY26e, 1x2 analog tile)
Second-order, closed-loop, pseudo-differential VCO-based delta-sigma ADC with an on-chip Sinc3 CIC decimator (R = 64, 15-bit PCM at 312.5 kS/s). Author Zhishuai Zhang; links a paper (arXiv), a report and a verification document.

| | this project (`DeltaSigma_ADC_2nd`) | tt-vco-adc |
|---|---|---|
| Architecture | second-order 1-bit switched-capacitor loop, self-biased inverter OTA | second-order closed-loop VCO-based, 7-stage ring, pseudo-differential |
| Clock, OSR, band | 1.024 MHz, 256, 2 kHz | 20 MHz, 200, 50 kHz |
| Decimator | on-tile CIC3, R = 256, serial 16-bit output | on-tile Sinc3, R = 64, parallel 15-bit PCM |
| Input level used | 0.15 V per side, Vref 0.3 V (half scale) | -6 dBFS (+/-0.15 V per side) |
| SNDR, typical | 73.7 to 78.5 dB single-ended; 84 to 87 dB pseudo-differential (strict, in-band) | 77.2 dB (CIC), 75.2 dB (raw, Hann), 75.0 to 76.2 dB with noise |
| Corners | warm corners and tt/-40 pass; ss/-40 at 1.62 V fails (54 dB at 83 % of full scale, inverter OTA) | 8 extracted corners + VDD +/-10 %: CIC 74.3 to 80.0 dB, no limit cycling |
| Noise | kT/C + 100 uV reference stand-in; no OTA device noise | BSIM4 thermal + 1/f, 23.9 uVrms (100 Hz to 50 kHz) |
| Mismatch | deterministic one-at-a-time and lumped draws (5 draws at tt/125: 81.7 to 87.1 dB) | 24-seed Monte Carlo, Pelgrom values |
| Supply current | 628 uA single-ended, 1.08 mA differential at tt/125; 486 uA differential at tt/27 | 167 uA analog + feedback digital; 269 uA full chip |
| Power (1.8 V) | about 1.1 mW single-ended, 1.9 mW differential at tt/125 | 301 uW (ADC), 484 uW (full chip) |
| Layout | analog cells with DRC and LVS; not assembled, not extracted | full 161 x 226 um tile, flat PEX, Tiny Tapeout precheck 16/16 |
| Silicon | none | none |

Schreier FoM = SNDR + 10 log10(BW / P). Ours (computed here, with this repository's own arithmetic): about 148 dB at tt/27 pseudo-differential (84.9 dB, 2 kHz, 875 uW), about 147 dB at tt/125 pseudo-differential (86.8 dB, 1.94 mW), about 136 dB at tt/125 single-ended. Theirs (reported): 160.0 dB analog core, 158.4 dB ADC + feedback digital. Their DR-based variants and SNDR conditions differ; the numbers are not strictly comparable.

Where they are ahead: complete extracted layout, device noise, 24-seed Monte Carlo, an 8-corner signoff that passes, lower power.
What differs here: a switched-capacitor loop, a 2 kHz band at a 1.024 MHz clock, a documented trail of false limits, and the differential common-mode and second-harmonic findings.

## tt_um_tilesos_dual_adc (Tiny Tapeout, 2x2 analog tile)
Two first-order ADCs on one input: a VCO pulse-frequency path and a first-order switched-capacitor delta-sigma modulator; 500 kHz clock, OSR 128; raw outputs, off-chip decimation. Its datasheet lists about 44 dB (7.1 bits) only as a historical, unrecomputed figure that it says is not a supported claim, and states that no transistor-level SNDR is claimed for the selected point (the 8,192-bit run did not complete). Strong on assembled and extracted layout, coexistence and fault-injection checks; a different target (about 7 bits, first order, no on-chip decimator).

## Other titles seen in the search, not read
A Tiny Tapeout "Dual-Path Noise-Shaping ADC" (ttsky26c/265, not the repository above unless the names coincide); Sky130 SAR ADCs (JKU 12-bit non-binary, SKY130_SAR-ADC): another architecture.

## Use in the paper (done 27 December)
`paper/paper_2nd.tex` has a section "Related Open-Source Work" and a bibliography entry for tt-vco-adc (Z. Zhang, arXiv:2612.18739 as given in its README, not checked online; github.com/Arcadia-1/tt-vco-adc). It states our SNDR definition next to their reported figures and the gaps (no OTA device noise, no Monte Carlo, no assembled layout, ss/-40 not passing at 1.62 V). tilesos_dual_adc (Tyler McClure, github.com/TilesOS/tt_um_tilesos_dual_adc, "Dual-Path Noise-Shaping ADC") is cited too. Correction: its datasheet lists 44.3 / 43.2 dB (7.07 / 6.88 bits) only as *historical, unrecomputed* values from a helper that counted out-of-band harmonics, and says they are not supported performance claims; the raw records are gone. The "about 44 dB" above must not be read as their result.

## Their OTA, tried here (27 December)
Their integrator amplifier is a 5-transistor differential pair (NMOS input 48/3 um, PMOS mirror load 16/2, tail 8/2) in a continuous-time resistor integrator at 20 MHz, passing 8 corners down to -20 C. Moving it into this switched-capacitor loop was screened statically (`docs/OTA5T_SCREEN.md`): inconclusive in the loop, see that file. Their lowest temperature is -20 C, so a -20 C claim here is comparable in range, not in method.
