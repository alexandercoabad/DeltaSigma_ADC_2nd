![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# Second-order delta-sigma ADC (OSR 256, Sky130 1.8 V) with a CIC3 decimator

An open-source study and Tiny Tapeout tile for a **second-order, single-bit, switched-capacitor delta-sigma ADC** aimed at 12 bits (about 74 dB) in a 2 kHz band (OSR 256, 1.024 MHz clock), with a **3rd-order CIC decimator (R = 256)**. It follows the first-order 10-bit design in `DeltaSigma_ADC_1v8` and is written to be read and reproduced: every number below comes from a workflow in `.github/workflows/` and a result file in `results/`.

## Layout
Link to 3D viewer: https://gds-viewer.tinytapeout.com/?model=https://alexandercoabad.github.io/DeltaSigma_ADC_2nd/tinytapeout.oas&pdk=sky130A

The routed tile is shown in the section "Routed 2x2 tile" below.

**What is in the tile:** the submitted top cell `tt_um_alexandercoabad_dsm2_adc` (2x2 analog tile with VAPWR) holds the 3.3 V fully differential second-order modulator (OTAs, switches, capacitor arrays, CMFB, comparator, replica, level shifters) and the CIC3 decimator macro with its 1.8 V clock generator (`src/project.v` is the macro; 16-bit code sent serially on `uo_out[0]` SDO and `uo_out[1]` FS). It passes the Tiny Tapeout precheck, 19 of 19 (see "Routed 2x2 tile" below). Pin map and operation: `docs/info.md`.

**What is simulation only:** every performance number (SNDR, current, noise, corners) comes from schematic-level ngspice runs of the loop (two integrators on a self-biased inverter OTA, transmission-gate switches, replica common mode, one-bit DAC, StrongARM latch, transistor CMFB). The 3.3 V loop is now laid out and assembled in the tile (DRC and precheck clean), but it has no device-level LVS, no extraction and has not been re-simulated with the layout; nothing has been measured on silicon.

## layout2: blocks reused from the first-order 3.3 V tile (28 Dec 2026)

Copied unchanged from the first-order repo (DeltaSigma_ADC, `layout/blocks`, `layout/<cell>`, `layout/tile2x2`), except the decimator, which is the new 1x1 macro (GDS run #157, commit in `decimator_commit_id.json`). Sizes from the GDS bounding boxes.

| block | file | size (um) | instances in the 2nd-order tile | pins |
|---|---|---|---|---|
| OTA, OTA_SCALE 0.5 (header 150/0.5, pfet 64/2, nfet 16/2, footer 50/0.5) | `blocks/ota_core.gds` | 50.93 x 41.11 | 4 | vdda gnd g out en enb |
| vcm replica (1/4 of the OTA) | `blocks/vcm_replica.gds` | 25.74 x 37.19 | 1 | vcm vdda gnd en enb |
| comparator (StrongARM + NOR latch) | `blocks/comp_compact.gds` | 69.91 x 38.63 | 1 | inp inn clk q qb vdda gnd |
| level shifter, DOWN 3.3 V to 1.8 V | `blocks/levelshift.gds` | 12.29 x 16.93 | 1 (comparator output to the decimator) | in out vddl gnd |
| CIC3 decimator + 1.8 V clock generator, 1x1 macro | `blocks/tt_um_cic3_decimator.{gds,lef,v}` | 161.00 x 111.52 | 1 | TT digital pins; uio_out[2..7] and uio_oe[7] carry p1a p1ab p1 p1b p2 p2b cc |
Schematics and extracted netlists of the four analog blocks are in `schematics/` (the `*_sch.spice` are the LVS references; the `*_ext.spice` are Magic extractions). `tile_flow/` is the first-order tile assembly flow to adapt (`topdef.py` = blocks, floorplan and nets as data; `top_geom.py` = placement and overlap check; `top_route.py` = router; `check_tile.sh` = DRC/LVS of the tile; `pex/`, `pex_rc/` = extraction notes). `def/` holds the 2x2 3.3 V template (die 319.24 x 225.76 um, 51 pins).

## Not reusable (drawn new in layout1 or still open)
switch 8/24 (layout1), set E capacitor arrays and vcm capacitor (layout1), up level shifters, CMFB inverter and sense resistor; all of these were drawn afterwards and are in the routed tile of 29 Dec. The 1.8 V cells of the second-order repo (`ota80`, `vcm80`, `tg16`, `latch`, `mim50`) use 01v8 devices and are not included.

## Caveats
- The comparator is a different StrongARM from the latch in `sim/dsm2_fd.py` (real_latch); the loop must be re-simulated with this comparator as laid out.
- The OTA is the 0.5-scale core (634 uA at ss/-40 2.97 V, 1.88 mW per loop in the simulations); the 0.25 version (389 uA) has no layout.
- These cells were DRC and LVS clean in the first-order repo; I have not re-run LVS on the copies here. The tile-level DRC (KLayout deck) and the Tiny Tapeout precheck were run on the assembled top, which contains them.

# Routed 2x2 tile (3.3 V loop), DRC clean and precheck passed (29 to 30 December 2026)

![Routed 2x2 3.3 V tile: CIC3 decimator macro top left, OTAs and capacitor arrays below, power stripes at the right](docs/img/deltasigma_adc_2nd_top_layout.png)

Layer view of the final top GDS `tt_um_alexandercoabad_dsm2_adc` (319.24 x 225.76 um): the 1.8 V CIC3 decimator macro with its clock generator at the top left, the thick-oxide OTAs, switches and MIM capacitor arrays below it, and the VGND, VDPWR and VAPWR stripes on met4 at the right.

**Result (29 Dec):** 39 blocks placed (47,763 um2, 66.3 % of the die, no overlaps) and routed with 48 nets; KLayout sky130A DRC 0 on the routed top; a metal-only connectivity check shows no open and no short; the Tiny Tapeout precheck passes **19 of 19 checks on the submitted GDS (Actions `gds` run #216, commit a1c96f3; the earlier tile without the tie-offs passed in run #202, commit 0b3b684)**. The capacitor arrays no longer use metal 5 (Tiny Tapeout forbids it): the lanes were moved to met4 and the changed cell was LVS-checked again before the top was built on it (`docs/V33_CAP_SIDE_MET5.md`).

**The precheck needed three attempts.** Attempt 7 (my numbering of the tile versions, not the Actions run number) failed only the nwell-to-urpm check (the nwell of the CMFB pfet was 0.1 um from the urpm of the 1 MOhm sense resistor, 0.7 um needed, four places). The first fix trimmed the nwell and broke the n-tap enclosure (attempt 8, Magic DRC), because the tap layer had been missed and the whole-tile Magic DRC that the precheck uses had not been run. The second fix removed one side of the pfet guard ring and trimmed the well; run #202 passed. Other changes to the routed GDS: top cell renamed, a 10 nm met4 overshoot clipped, pin-purpose shapes and labels added (`docs/PRECHECK_NWELL_URPM.md`, `tools/finalize_tile.py`). Lesson: check a fix with the tool that decides, on the whole object, and first make sure that check can fail.

**Unused outputs (30 Dec):** the 22 unused tile outputs (uo_out[2..7], uio_out[0..7], uio_oe[0..7]) are now routed to VGND, as the Tiny Tapeout analog specification asks; the GDS of run #202 had them floating. The submitted GDS (`tt_submission`, md5 189739729a17ddf4397315213cc90990) is this version: `gds` run #216 passes 19 of 19 and `ci` run #215 (reproduce, container) is green, both at commit a1c96f3. Checked on the same file outside the precheck: KLayout sky130A DRC feol, beol and offgrid 0 items, a metal-only connectivity check with 48 nets, no open and no short (the 22 ties are in the ground net), no met5 and no via4. `info.yaml`: `tiles: "2x2"`, `analog_pins: 4` (ua[0] vin+, ua[1] vin-, ua[2] rp, ua[3] rn; vcm is made on chip and is not observable), `uses_vapwr: true`, workflow `tt-gds-action/custom_gds`.

**What this is and is not:** a layout with DRC, a metal-only connectivity check and the Tiny Tapeout checks passed. Not done: LVS with devices and parasitic extraction of the tile; the loop has not been re-simulated with the laid-out comparator, switches and routed wires; the power wires are 0.34 um wide with no straps (IR drop and electromigration unchecked); the CMFB pfet lost one guard-ring bar (not simulated); which CMFB half belongs to which integrator is an assumption; coupling of the 150 to 300 um clock-phase wires into analog nodes is unchecked. Every performance number in this README is from schematic-level ngspice runs; nothing has been measured on silicon.

## Why the tile is small enough (30 December 2026)

The 39 placed blocks add up to 47,764 um2, 66.3 % of the 72,072 um2 tile (bounding boxes); the free area next to the decimator macro (about 54,100 um2) is 55 % full. The area is set mostly by the capacitors: the loop capacitors are a quarter of the first sizing (4.9 pF per side, 9,650 um2 for both sides) and the vcm capacitor is 2 pF (919 um2), both checked in simulation before they were drawn (84.5 to 88.8 dB at ss/-40 C with small capacitors, 85.5 to 87.8 dB for 0 to 5 pF on vcm; single seeds). The same loop at the original 1.8 V sizing (19.5 pF per side, 50 pF on vcm) would need about 45,800 um2 of blocks against about 51,100 um2 free next to the decimator, which I do not expect to route. This is a statement about the two loops as simulated, not about the two supplies: the 1.8 V loop with small capacitors has since been simulated (30 December, in the separate 1.8 V repository: `dsm2-v18c`, one seed, and `dsm2-v18m`, with OTA noise and three random mismatch draws): with loop capacitors x0.25 (0.875 / 2.5 / 0.5 / 1 pF per side) and 10 pF on vcm it keeps 79.0 to 82.4 dB at the decimated output, and its blocks come to about 24,000 um2 (47 % of the free area, an estimate, not drawn). So the 1.8 V loop is not too big for the 2x2 tile by nature; it needed the same capacitor reduction. Details: `docs/V33_TILE_FIT.md` and `docs/V18_SMALL_CAPS.md` in the 1.8 V repository.

## Papers (28 December 2026)
The results are split into two papers for SMACD 2027 (4 pages each):
- **Paper 1, 1.8 V** (`paper/paper1_1v8.tex`, `.pdf`): the second-order loop on the inverter OTA, the second harmonic and its removal by a differential loop with transistor CMFB, the decimated output, and the minimum supply of 1.74 V at low temperature.
- **Paper 2, 3.3 V** (`paper/paper2_3v3.tex`, `.pdf`): the same topology with thick-oxide devices at 2.97 to 3.63 V. Decimated output 84.3 to 89.5 dB at nine corners, 12-bit level in simulation, before layout, extraction and silicon (`docs/V33_RESULTS.md`, `docs/V33_STABILITY.md`). The vcm capacitor can be 2 pF (output 85.5 to 87.8 dB for none, 1, 2 and 5 pF at ss/-40 C and tt/125 C, `docs/V33_VCM_CAP.md`); the CMFB half cell is laid out (`docs/V33_LAYOUT_CMFB_v3.md`, 28.66 x 28.685 um = 822 um2 in the third version, DRC, LVS and KLayout clean).
- Older `paper/paper_2nd.*` is the combined version and is superseded by the two above.
- Datasheet of the tile: `docs/info.md`. History: `docs/Project_History_DeltaSigma_ADC.docx`.

## Where it stands (27 December 2026; the 3.3 V and later results are in the table below and in the papers)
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
| **Differential loop with a transistor CMFB (sense resistors 1 to 5 MOhm, 20 um inverters), half scale, tone bin 7 or 9** | strict in-band 81.0 to 87.1 dB at five corners (seed scatter up to 4.8 dB at tt/-40); decimated output 82.4 to 84.9 dB at the warm corners and **76.9 dB at ss/-40** (1.62 V, HD3 -59 dBc outside the band); 1 MOhm as good as 5 MOhm; supply current 2.4x single-ended; ss/-40 at 0.25 V: 54.0 to 64.7 dB | `docs/DIFF_LOOP_STATUS.md`, `docs/FD4_FINDING.md`, `docs/SPUR_FINDING.md` |
| Common-source OTA with a mirror-set PMOS load, tried against the ss/-40 problem; **closed** | **negative**: stage current constant (153 to 251 uA) but the decimated output is 32 to 75 dB in all 28 N = 8192 runs (ideal sink and real 230 kOhm resistor reference agree); inverter loop 81 to 88 dB at the warm corners. Warm corners lose the integrator-2 common mode to the low rail; ss/-40 keeps it but has HD3 -31 dBc that grows with current. Only ff/-40 passes (74.5 dB). Cause not tested | `docs/CS_OTA_FINDING.md`, `docs/CS_OTA_REFERENCE.md` |
| Push-pull OTA with a mirror-set PMOS current, tried against the ss/-40 problem; **closed** | **negative**: static check (gain 179 to 226 at 38 to 42 uA) did not predict the loop; decimated output 39.1 to 70.0 dB in all 12 N = 8192 runs at 0.25 V (inverter loop 81 to 88 dB at the warm corners); ss/-40 HD3 -29.9 dBc, unchanged by the coupling capacitor (1.5, 3, 6 pF); 0.15 V ss/-40: 67.1 dB. None reaches 74 dB | `docs/PP_OTA.md` |
| **Check against tt-vco-adc and an OTA noise estimate** | the reference verifies 8 corners without ss/-40, at -6 dBFS with HD3 in band, device noise as a separate analysis. This design at half scale, decimated output: 76.9 to 84.9 dB at five corners (kT/C + reference noise only). With an ngspice `.noise` estimate of the first-integrator OTA: 74.7 to 77.6 dB (bound) or 76.5 to 80.8 dB (SC transfer, theory). Reference-matched corner table `dsm2-ref8`: written, not run | `docs/VCO_REFERENCE_CHECK.md`, `sim/ota_noise_ac.py` |
| **Decimated output and minimum supply (1.8 V)** | the 2625 Hz spur at ss/-40 is the third harmonic of the tone (3 x 875 Hz), not an idle tone; the decimator has no guard band, so 2 to 4 kHz folds into the band: output 76.5 to 77.1 dB against 84 to 90 dB in band. At 0.25 V per side the output is 61.5 / 71.9 / 81.3 / 86.7 dB at 1.66 / 1.70 / 1.74 / 1.80 V: **specify VDD >= 1.74 V at low temperature** | `docs/CIC3_OUTPUT_FINDING.md`, `docs/DIFF_LOOP_STATUS.md` |
| **Temperature map at 1.62 V (dsm2-tmin, 12 runs, one seed)** | output (74 dB target): ss/27 C 80.0, ss/0 C 78.7 (half scale), tt/-20 C 80.3, tt/-30 C 74.3; **ss/-20 C 73.0 / 66.4, ss/-30 C 69.8 / 57.0** (79.3 only with tone bin 7); ss/-30 C at 1.70 V 76.1. Claim: 12 bits from 0 C at 1.62 V; -20 C needs about 1.70 V, -30 C about 1.74 V | `docs/TMIN_FINDING.md`, `results/hd2/tmin/` |
| 5-transistor OTA of tt-vco-adc in this loop; **inconclusive** | static screen: PMOS-input version has a common-mode window of 0.68 to 0.90 V shared by ss/-40 and tt/125; in the loop the ss/-40 aliveness run failed, cause not found | `docs/OTA5T_SCREEN.md`, `sim/ota5t_dc.py` |
| **3.3 V thick-oxide loop (g5v0d10v5), same topology** | the ss/-40 C starvation is gone: output 85 to 90 dB at ss/-40 C, 2.97 V (1.8 V loop: 54 dB); OTA 144 uA at 2.97 V against 1.3 uA at 1.62 V; works down to 2.7 V, fails at 2.5 V; tt/27, tt/125, ff/-40 87 to 88 dB (seed 2); solver settings move ff/-40 C by up to 7 dB; OTA x0.5 still 88.7 dB at 1.16 mW; vcm 5 pF and loop capacitors x0.5 or x0.25 keep 87 to 90 dB; 1.9 to 9.3 mW. Single seeds, **no OTA noise and no mismatch in the loop** | `docs/V33_RESULTS.md`, `docs/V33_PLAN.md`, `docs/V33_REUSE.md`, `docs/V33_AREA.md` |
| OTA noise in the 3.3 V loop | static .noise 7.7 uV rms (1 Hz to 2 kHz, ss/-40 C), mostly flicker; in the loop (`dsm2-v33n`) it costs 1.7 to 3.3 dB at the output, much less than my hand estimate of 75 to 80 dB (`V33_RESULTS.md`, corrected). Small capacitors with noise and mismatch (`dsm2-v33m`): ss/-40 84.5 to 88.8 dB; the warm corners stopped in the solver | `sim/run_dsm2_fd_vn.py`, `sim/ota_noise_psd.py` |
| vcm capacitor of the 3.3 V loop (`dsm2-v33v`, `dsm2-v33w`, set E caps, 29 Dec) | output 86.3 / 85.5 dB with no capacitor, 87.7 / 86.2 (1 pF), 87.7 / 86.8 (2 pF), 87.8 / 86.4 dB (5 pF) at ss/-40 C and tt/125 C; strict 79.2 to 84.0 dB; one seed; no ff corner, no mismatch. 2 pF as a thick-oxide MOS capacitor is laid out: 30.05 x 30.59 um = 919 um2 against 6,342 um2 for the 10 pF MIM array; Magic DRC 0, Netgen LVS pass (4 fault checks fail), KLayout feol/beol/offgrid 0, extracted 1.95 pF at 1.65 V tt (1.89 to 2.03 pF over six corners, under 4 % change from 0.8 to 2.1 V); loop not re-simulated with it | `docs/V33_VCM_CAP.md`, `docs/V33_LAYOUT_VCMCAP.md`, `layout/moscap/` |
| Top of the 3.3 V tile: placed, routed, precheck passed (29 to 30 Dec) | 39 real block GDS in the 319.24 x 225.76 um tile (47,763 um2 = 66.3 % of the die, 0 overlaps, smallest gap 2.01 um, clear of the power stripes); 48 nets routed; KLayout DRC 0; metal-only connectivity check: no open, no short; Tiny Tapeout precheck 19 of 19 (`gds` run #216, commit a1c96f3, with the 22 unused outputs tied to VGND; run #202 before the ties); cap_side moved from met5 to met4. **No LVS with devices, no extraction, loop not re-simulated with the layout**; power wires 0.34 um; the CMFB halves sit on the right of the tile, well away from the OTAs (distances from `layout/top/placement.csv`, not stated here) | `docs/V33_TOP_PLACEMENT.md`, `docs/V33_CAP_SIDE_MET5.md`, `docs/PRECHECK_NWELL_URPM.md`, `layout/top/` |
| CMFB half cell layout (inverter + 1 MOhm sense resistor, 3.3 V) | 28.66 x 28.685 um = 822 um2 in the third version (1,710, then 1,192; spacings tightened, same circuit); Magic DRC clean, Netgen LVS passes (negative tests fail), KLayout sky130A_mr feol/beol/offgrid 0; R 1.002 MOhm, trip point 1.605 to 1.649 V in ngspice; no parasitic extraction; LVS does not check the resistor length | `docs/V33_LAYOUT_CMFB_v3.md`, `layout/cmfb_half/` |
| Solver stops at the warm 3.3 V corners | tt/27 and tt/125 repeated at default tolerances (`dsm2-v33f`): output 86.7 to 87.7 and 84.3 to 85.9 dB; the stops are deterministic and disappear with a 1 to 10 fF capacitance at every node (`dsm2-v33s`, results neutral to 0.9 dB) | `docs/V33_STABILITY.md`, `sim/run_dsm2_fd_x.py` |
| **CIC3 pruned, one shared comb, 1x1 tile** | bit-exact when unpruned, within 1 LSB of the 16-bit code when pruned (12 recorded streams within 0.5 dB); cell area -24 % (10,889 to 8,258 um2, Yosys); `cic3q_ser` (no output register) passed the 1x1 GDS flow (run #152: 60.9 % utilisation, 168 flip-flops, precheck 19/19, gl_test 5/5) | `docs/CIC3_PRUNED.md`, `docs/CIC3_1X1.md` |
| Analog layout | single-ended point-D cells drawn with Magic/KLayout DRC and Netgen LVS (OTA core, vcm replica, 16x switch, StrongARM latch, 50 pF MIM); no tile assembly, no extraction | `layout_pointD` |

Not done: Monte Carlo mismatch; strict multi-seed noisy numbers at all corners; device noise in the transient (an estimate exists, `docs/VCO_REFERENCE_CHECK.md`); noise of the second integrator and the CMFB devices; parasitics; area of the 50 pF capacitor (MIM about 35,000 um2) and of the differential pair; silicon. 3.3 V loop in a 2x2 tile: placed and routed (29 Dec, 66.3 % of the die in block boxes), DRC and precheck clean (run #216, outputs tied), but without device-level LVS or extraction (see the table row above). The layout1 capacitor arrays had met5 pin lanes; they were redrawn on met4 (`docs/V33_CAP_SIDE_MET5.md`).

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
- Workflows (Actions, manual dispatch): `dsm2-coldfix`, `dsm2-dtests`, `dsm2-dsweep`, `dsm2-noise`, `dsm2-skip`, `dsm2-bin1`, `dsm2-ota`, `dsm2-ss40`, `dsm2-ss40fix`, `dsm2-rerun`, `dsm2-numeric`, `dsm2-bins`, `dsm2-hd2` to `dsm2-hd2f`, `dsm2-fd`, `dsm2-fd2`, `dsm2-fd3`, `dsm2-cs`, `dsm2-cs2`, `dsm2-cs3`, `dsm2-pp`, `dsm2-ref8` (not run), `gds`, `test`. The differential loop is `python3 sim/run_dsm2_fd.py <corner> 8192 <bin> out.json ... cmfb=1e-3` (netlist `sim/dsm2_fd.py`).
- Digital: `make -C test` (cocotb, bit-exact against `test/cic_model.py`); the GDS flow runs in the `gds` workflow.

## Documents
`docs/DESIGN_TARGETS.md` (targets and status), `docs/LOOP_SIM.md`, `docs/SWITCH_FINDING.md`, `docs/COLD_SWITCH.md`, `docs/BIN1_FINDING.md`, `docs/RERUN_FINDING.md`, `docs/SS40_FINDING.md`, `docs/CIC3_NOTES.md`, `docs/REUSE_MAP.md`, `docs/HD2_FINDING.md`, `docs/FD_FINDING.md`, `docs/CS_OTA_FINDING.md`, `docs/CS_OTA_REFERENCE.md`, `docs/PP_OTA.md`, `docs/VCO_REFERENCE_CHECK.md`, `docs/DIFF_LOOP_STATUS.md`, `docs/RELATED_WORK.md` (comparison with two open Tiny Tapeout ADCs), `docs/LESSONS_TIME.md`; the papers are `paper/paper1_1v8.tex` and `paper/paper2_3v3.tex` (`paper/paper_2nd.*` is the superseded combined version).
`docs/OTA_FINDING.md` and the bin-9 sections of older findings are superseded by `BIN1_FINDING.md`.

## Licence and contact
Apache-2.0 (see `LICENSE`). Alexander Co Abad, Department of Electronics, Computer and Electrical Engineering, De La Salle University, Manila. Built for the SMACD 2027 Open-Source Design Challenge and for teaching.

## Tiny Tapeout
This is a Tiny Tapeout Verilog project. Documentation of the tile: `docs/info.md`; pin map and tests: `test/README.md`; more at https://tinytapeout.com.
