![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# Second-order delta-sigma ADC (OSR 256, Sky130 1.8 V) with a CIC3 decimator

An open-source study and Tiny Tapeout tile for a **second-order, single-bit, switched-capacitor delta-sigma ADC** aimed at 12 bits (about 74 dB) in a 2 kHz band (OSR 256, 1.024 MHz clock), with a **3rd-order CIC decimator (R = 256)**. It follows the first-order 10-bit design in `DeltaSigma_ADC_1v8` and is written to be read and reproduced: every number below comes from a workflow in `.github/workflows/` and a result file in `results/`.

**What is in the tile:** the digital half only. `src/project.v`: CIC3 decimator (25-bit word, 16-bit code sent serially on `uo[0]` SDO and `uo[1]` FS, input bit on `ui[0]`), plus the standard-cell clock generator. It passes the Tiny Tapeout GDS flow. See `docs/info.md`.

**What is simulation only:** the analog modulator (two integrators on a self-biased 20/20 um inverter OTA, transmission-gate switches, replica common mode, one-bit DAC, StrongARM latch). No layout of the analog part exists and nothing has been measured on silicon.

## Where it stands (26 December 2026)
Working point D: 16x switches (nfet 8 um, pfet 24 um), OTA core 80 um, Vref 0.3 V, input 0.15 V, 50 pF on the common-mode node, StrongARM latch; ngspice, Sky130 01v8, N = 8192.

| result | value | where |
|---|---|---|
| Strict SNDR, tt/27, tone bin 9, noiseless | 97.3 dB | `docs/BIN1_FINDING.md` |
| Strict SNDR, ss/-40, kT/C + 100 uV reference noise, bins 6 to 8, three seeds | 76.4 to 84.2 dB (mean 80.0), target 74 | `docs/SS40_FINDING.md` |
| Noiseless, six corners, tone bin 3, bins 0 to 6 counted as signal | 81.8 to 91.4 dB (flattered: about 6 dB at the older base point; strict is lower) | `docs/COLDFIX_FINDING.md` |
| 2.048 MHz (4 kHz band) | works at five corners, **ss/-40 fails** (37.8 dB, complete record); 1.536 MHz also fails (35.5 dB) | `docs/RERUN_FINDING.md` |
| Cost | mean analog supply current 3.1 to 3.6x the earlier point (283 uA at tt/27) | `docs/DTESTS_FINDING.md` |

Not done: strict SNDR at tt/125, ss/125, ff/-40 and tt/-40; device noise; layout and parasitics; area of the larger switches, OTA and 50 pF capacitor; silicon.

## What went wrong on the way (each looked like a circuit limit)
1. Common-mode node without a capacitor moved with the signal (53.5 dB): 4x switches and 50 pF fixed it (`docs/SWITCH_FINDING.md`).
2. One metastable sample of the behavioural comparator at ss/125 looked like distortion (`docs/SS_CORNER_FINDING.md`, `docs/LATCH.md`).
3. The transmission-gate resistance hole at mid-supply with cold, slow OTAs (`docs/COLD_SWITCH.md`).
4. A "bin-1 spur" of -72 dBc was the analysis: the plain mean was removed before the Hann window (`docs/BIN1_FINDING.md`). Moving the tone from bin 3 to bin 9 and changing the OTA width had seemed to change it.
5. A "lost loop" and a "lock-up" were ngspice early stops whose records the script padded with the last value (`docs/RERUN_FINDING.md`, `docs/SS40_FINDING.md`). `sim/run_dsm2.py` now checks completeness and retries; `sim/scan_padded.py` scans saved bit streams.

The history with the dead ends is in `docs/Project_History_DeltaSigma_ADC.docx`, section 4.9 is written for teaching; `docs/BINS_FOR_STUDENTS.md` explains FFT bins with these numbers.

## How SNDR is defined here
Hann window, window-weighted mean removed, tone exactly on a bin (fin = M x fclk / N = M x 125 Hz at N = 8192), signal = the tone's three bins, noise + distortion = the other bins to 2 kHz (16 bins). Older tables used the harness definition (tone window M-3..M+3 as signal), which at bin 3 also swallows bin 1 and HD2. Quote strict SNDR, the tone bin and N together.

## Reproduce
- Behavioural: `model/` (`model/sweeps/s8_osr256.py`, `s9_cic_osr256.py`), results in `model/results/`.
- Transistor-level run: `python3 sim/run_dsm2.py <corner> 8192 <tone bin> out.json osr=256 temp=27 cvcm=50e-12 real_latch=1 tg_scale=16 vref=0.3 vin_amp=0.15` (needs ngspice and `SKY130PR` pointing at a clone of `google/skywater-pdk-libs-sky130_fd_pr`, `OTA_WP=OTA_WN=80`). A run takes 15 to 60 minutes.
- Workflows (Actions, manual dispatch): `dsm2-coldfix`, `dsm2-dtests`, `dsm2-dsweep`, `dsm2-noise`, `dsm2-skip`, `dsm2-bin1`, `dsm2-ota`, `dsm2-ss40`, `dsm2-ss40fix`, `dsm2-rerun`, `dsm2-numeric`, `dsm2-bins`, `gds`, `test`.
- Digital: `make -C test` (cocotb, bit-exact against `test/cic_model.py`); the GDS flow runs in the `gds` workflow.

## Documents
`docs/DESIGN_TARGETS.md` (targets and status), `docs/LOOP_SIM.md`, `docs/SWITCH_FINDING.md`, `docs/COLD_SWITCH.md`, `docs/BIN1_FINDING.md`, `docs/RERUN_FINDING.md`, `docs/SS40_FINDING.md`, `docs/CIC3_NOTES.md`, `docs/REUSE_MAP.md`; the paper is `paper/paper_2nd.tex` (four pages).
`docs/OTA_FINDING.md` and the bin-9 sections of older findings are superseded by `BIN1_FINDING.md`.

## Licence and contact
Apache-2.0 (see `LICENSE`). Alexander Co Abad, Department of Electronics, Computer and Electrical Engineering, De La Salle University, Manila. Built for the SMACD 2027 Open-Source Design Challenge and for teaching.

## Tiny Tapeout
This is a Tiny Tapeout Verilog project. Documentation of the tile: `docs/info.md`; pin map and tests: `test/README.md`; more at https://tinytapeout.com.
