![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# Second-order delta-sigma ADC (OSR 256, Sky130 1.8 V) with a CIC3 decimator

An open-source study and Tiny Tapeout tile for a **second-order, single-bit, switched-capacitor delta-sigma ADC** aimed at 12 bits (about 74 dB) in a 2 kHz band (OSR 256, 1.024 MHz clock), with a **3rd-order CIC decimator (R = 256)**. It follows the first-order 10-bit design in `DeltaSigma_ADC_1v8` and is written to be read and reproduced: every number below comes from a workflow in `.github/workflows/` and a result file in `results/`.

**What is in the tile:** the digital half only. `src/project.v`: CIC3 decimator (25-bit word, 16-bit code sent serially on `uo[0]` SDO and `uo[1]` FS, input bit on `ui[0]`), plus the standard-cell clock generator. It passes the Tiny Tapeout GDS flow. See `docs/info.md`.

**What is simulation only:** the analog modulator (two integrators on a self-biased inverter OTA, transmission-gate switches, replica common mode, one-bit DAC, StrongARM latch), single-ended and pseudo-differential. Single-ended analog cells have been laid out and checked (DRC, LVS) but not assembled or extracted; nothing has been measured on silicon.

## Where it stands (27 December 2026)
Working point D: 16x switches (nfet 8 um, pfet 24 um), OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on the common-mode node, StrongARM latch; ngspice, Sky130 01v8, N = 8192.

| result | value | where |
|---|---|---|
| Strict SNDR, tt/27, tone bin 9, noiseless | 97.3 dB | `docs/BIN1_FINDING.md` |
| Strict SNDR, ss/-40, kT/C + 100 uV reference noise, bins 6 to 8, three seeds | 76.4 to 84.2 dB (mean 80.0), target 74 | `docs/SS40_FINDING.md` |
| Noiseless, six corners, tone bin 3, bins 0 to 6 counted as signal | 81.8 to 91.4 dB (flattered: about 6 dB at the older base point; strict is lower) | `docs/COLDFIX_FINDING.md` |
| 2.048 MHz (4 kHz band) | works at five corners, **ss/-40 fails** (37.8 dB, complete record); 1.536 MHz also fails (35.5 dB) | `docs/RERUN_FINDING.md` |
| Cost | mean analog supply current 3.1 to 3.6x the earlier point (283 uA at tt/27) | `docs/DTESTS_FINDING.md` |
| Strict SNDR, single-ended, tt/125, 0.15 V (half scale) | 73.7 dB (L 0.5), 77.0 dB (L 1.0, W 80); 78.5 to 82.2 dB at ss/125, tt/-40, tt/27; ss/-40 starts dead (L 1.0, W 80), one seed | `docs/HD2_FINDING.md` |
| Second harmonic at tt/125 | -74.1 dBc, from the static curve of the inverter OTA; not settling, switches or gain | `docs/HD2_FINDING.md` sections 1 to 6 |
| **Pseudo-differential loop, ideal common-mode feedback (1 mS)** | 83.9 to 86.8 dB strict at five corners, 91.8 dB at 0.25 V, HD2 -88.6 dBc or lower, 1 to 3 % mismatch costs 0 to 3 dB; supply current 1.7x; without the feedback 52.7 dB | `docs/HD2_FINDING.md` section 9, `docs/FD_FINDING.md` |
| Common-source OTA with a mirror-set PMOS load, tried against the ss/-40 problem; **closed** | **negative**: stage current constant (153 to 251 uA) but the decimated output is 32 to 75 dB in all 28 N = 8192 runs (ideal sink and real 230 kOhm resistor reference agree); inverter loop 81 to 88 dB at the warm corners. Warm corners lose the integrator-2 common mode to the low rail; ss/-40 keeps it but has HD3 -31 dBc that grows with current. Only ff/-40 passes (74.5 dB). Cause not tested | `docs/CS_OTA_FINDING.md`, `docs/CS_OTA_REFERENCE.md` |
| Push-pull OTA with a mirror-set current; **closed** | **negative**: static gain 179 to 226 at 38 to 42 uA, but the decimated output is 39 to 70 dB over the corners (e.g. ss/-40 39.1, tt/27 63.3, tt/-40 69.1, ff/-40 70.0), in-band 29.9 to 71.0 dB, supply current 199 to 353 uA | `docs/PP_OTA.md` |
| 5-transistor OTA of tt-vco-adc, tried as a third replacement; **inconclusive** | static screen only: PMOS-input version has gain 105 to 147 and a common-mode window of 0.68 to 0.90 V that exists at both ss/-40 and tt/125; NMOS-input has no overlap. In the loop (fixed vcm from a divider) the ss/-40 aliveness run failed, cause not found; no full run, not a clean negative | `docs/OTA5T_SCREEN.md`, `sim/ota5t_dc.py` |
| **Decimated output (CIC3, R = 256) at ss/-40, 1.62 V** | 76.5 to 77.1 dB against 84 to 90 dB in-band (five records): the 2625 Hz spur is HD3 of the tone (3 x 875 Hz) folding into the band, not an idle tone; the decimator has no guard band; HD3 depends on the tone bin by up to 10 dB | `docs/CIC3_OUTPUT_FINDING.md`, `docs/DIFF_LOOP_STATUS.md` |
| **3.3 V thick-oxide option (dsm2-v33, 8 of 10 jobs)** | the ss/-40 C failure is gone in simulation: output SNDR 85.1 to 90.1 dB at ss/-40 C, 2.97 V (1.8 V loop: 54 dB), 86.9 to 89.3 dB at tt/125, ss/125, ff/125, tt/-40; every completed run is 11 to 16 dB above 74 dB. Not shown: tt/27 and ff/-40 (solver stops), device noise, level shifters, shuttle 3.3 V supply, layout; power 1.9 to 7.3 mW | `docs/V33_SCREEN.md` |
| **Minimum supply at low temperature (agreed)** | specify **VDD >= about 1.74 V at low temperature**: at ss/-40, 0.25 V per side, output 61.5 / 71.9 / 81.3 / 86.7 dB at 1.66 / 1.70 / 1.74 / 1.80 V; the 74 dB line is crossed near 1.71 V. Header width and low-threshold cores do not fix it | `docs/DIFF_LOOP_STATUS.md` |
| **Temperature map at 1.62 V (dsm2-tmin, 12 runs)** | output SNDR (74 target): ss/27 C 80.0 (83 % FS), ss/0 C 78.7 (half scale), tt/-20 C 80.3, tt/-30 C 74.3; **ss/-20 C 73.0 / 66.4, ss/-30 C 69.8 / 57.0** (79.3 only with tone bin 7). With 1.70 V ss/-30 C gives 76.1. Claim: 12 bits from 0 C at 1.62 V; -20 C needs VDD >= 1.70 V, -30 C about 1.74 V. Single seed | `docs/TMIN_FINDING.md` |
| Analog layout | single-ended point-D cells drawn with Magic/KLayout DRC and Netgen LVS (OTA core, vcm replica, 16x switch, StrongARM latch, 50 pF MIM); no tile assembly, no extraction | `layout_pointD` |

Not done: a real (circuit) common-mode feedback; Monte Carlo mismatch; strict multi-seed noisy numbers at all corners; device noise; parasitics; area of the 50 pF capacitor (MIM about 35,000 um2) and of the differential pair; silicon.

## What went wrong on the way (each looked like a circuit limit)
1. Common-mode node without a capacitor moved with the signal (53.5 dB): 4x switches and 50 pF fixed it (`docs/SWITCH_FINDING.md`).
2. One metastable sample of the behavioural comparator at ss/125 looked like distortion (`docs/SS_CORNER_FINDING.md`, `docs/LATCH.md`).
3. The transmission-gate resistance hole at mid-supply with cold, slow OTAs (`docs/COLD_SWITCH.md`).
4. A "bin-1 spur" of -72 dBc was the analysis: the plain mean was removed before the Hann window (`docs/BIN1_FINDING.md`). Moving the tone from bin 3 to bin 9 and changing the OTA width had seemed to change it.
5. A "lost loop" and a "lock-up" were ngspice early stops whose records the script padded with the last value (`docs/RERUN_FINDING.md`, `docs/SS40_FINDING.md`). `sim/run_dsm2.py` now checks completeness and retries; `sim/scan_padded.py` scans saved bit streams.
6. The 74 dB ceiling at tt/125 was a second harmonic, and it was not the switches, the settling or the gain: bisection with ideal blocks, a slower clock, wider devices, longer channels and an ideal copy of the OTA's own DC curve pointed to the shape of the static curve of the single-ended inverter (`docs/HD2_FINDING.md`).
7. The differential fix first made things worse (52.7 dB): the bit stream corrects only the difference, so the common mode ran to the rail. A strong common-mode feedback (1 mS; 0.3 mS was not enough) turned it into 86.8 dB. The lesson: a differential loop needs its own control of the common mode, and the first test of an idea can fail for a reason that is not the idea.

The history with the dead ends is in `docs/Project_History_DeltaSigma_ADC.docx`; sections 4.9 and 4.10 are written for teaching; `docs/BINS_FOR_STUDENTS.md` explains FFT bins with these numbers.

## How SNDR is defined here
Hann window, window-weighted mean removed, tone exactly on a bin (fin = M x fclk / N = M x 125 Hz at N = 8192), signal = the tone's three bins, noise + distortion = the other bins to 2 kHz (16 bins). Older tables used the harness definition (tone window M-3..M+3 as signal), which at bin 3 also swallows bin 1 and HD2. Quote strict SNDR, the tone bin and N together.

## Reproduce
- Behavioural: `model/` (`model/sweeps/s8_osr256.py`, `s9_cic_osr256.py`), results in `model/results/`.
- Transistor-level run: `python3 sim/run_dsm2.py <corner> 8192 <tone bin> out.json osr=256 temp=27 cvcm=50e-12 real_latch=1 tg_scale=16 vref=0.3 vin_amp=0.15` (needs ngspice and `SKY130PR` pointing at a clone of `google/skywater-pdk-libs-sky130_fd_pr`, `OTA_WP=OTA_WN=80`). A run takes 15 to 60 minutes.
- Workflows (Actions, manual dispatch): `dsm2-coldfix`, `dsm2-dtests`, `dsm2-dsweep`, `dsm2-noise`, `dsm2-skip`, `dsm2-bin1`, `dsm2-ota`, `dsm2-ss40`, `dsm2-ss40fix`, `dsm2-rerun`, `dsm2-numeric`, `dsm2-bins`, `dsm2-hd2` to `dsm2-hd2f`, `dsm2-fd`, `dsm2-fd2`, `dsm2-fd3`, `dsm2-cs`, `dsm2-cs2`, `dsm2-cs3`, `dsm2-v33`, `dsm2-pp` (not run), `gds`, `test`. The differential loop is `python3 sim/run_dsm2_fd.py <corner> 8192 <bin> out.json ... cmfb=1e-3` (netlist `sim/dsm2_fd.py`).
- Digital: `make -C test` (cocotb, bit-exact against `test/cic_model.py`); the GDS flow runs in the `gds` workflow.

## Documents
`docs/DESIGN_TARGETS.md` (targets and status), `docs/LOOP_SIM.md`, `docs/SWITCH_FINDING.md`, `docs/COLD_SWITCH.md`, `docs/BIN1_FINDING.md`, `docs/RERUN_FINDING.md`, `docs/SS40_FINDING.md`, `docs/CIC3_NOTES.md`, `docs/REUSE_MAP.md`, `docs/HD2_FINDING.md`, `docs/FD_FINDING.md`, `docs/CS_OTA_FINDING.md`, `docs/CS_OTA_REFERENCE.md`, `docs/PP_OTA.md`, `docs/DIFF_LOOP_STATUS.md`, `docs/V33_SCREEN.md`, `docs/RELATED_WORK.md` (comparison with two open Tiny Tapeout ADCs), `docs/LESSONS_TIME.md`; `docs/OTA5T_SCREEN.md`, `docs/TMIN_FINDING.md`, `docs/CIC3_OUTPUT_FINDING.md`; the paper is `paper/paper_2nd.tex` (six pages; cites tt-vco-adc, Z. Zhang, arXiv:2612.18739, as related work).
`docs/OTA_FINDING.md` and the bin-9 sections of older findings are superseded by `BIN1_FINDING.md`.

## Licence and contact
Apache-2.0 (see `LICENSE`). Alexander Co Abad, Department of Electronics, Computer and Electrical Engineering, De La Salle University, Manila. Built for the SMACD 2027 Open-Source Design Challenge and for teaching.

## Tiny Tapeout
This is a Tiny Tapeout Verilog project. Documentation of the tile: `docs/info.md`; pin map and tests: `test/README.md`; more at https://tinytapeout.com.
