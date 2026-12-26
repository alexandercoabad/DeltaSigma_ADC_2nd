# Second harmonic of the 2nd-order loop: it comes from the OTA's static transfer curve (26 Dec 2026)

Setup of every run below unless stated: tt/125 C, tone bin 7 (N = 8192, 1.024 MHz), input 0.15 V, Vref 0.3 V, kT/C (nfac 2) + 100 uV reference noise, seed 1, 50 pF on vcm, StrongARM latch,
16x switches, OTA core 80 um (L 0.5) with 60 um header and 20 um footer. Strict SNDR = tone bins M-1..M+1 against all other in-band bins; HD2 = bins 2M-1..2M+1 in dBc. One seed, one run each,
so differences of 1 to 2 dB are not meaningful.

## 1. It is second-order distortion of the signal (dsm2-hd2)
HD2 -83.6 / -81.1 / -77.2 dBc at 0.05 / 0.075 / 0.1 V (strict 78.1 / 77.5 / 76.4 dB); the control at 0.15 V is -74.1 dBc / 73.7 dB. About 6 dB per doubling of amplitude.
Consequence: every SNDR quoted at 0.15 V is half-scale (Vref 0.3 V). At full scale HD2 will be worse; quote the amplitude with the number.

## 2. Not settling, not the switches (dsm2-hd2b, hd2c)
| variant | HD2 (dBc) | strict SNDR (dB) |
|---|---|---|
| control | -74.1 | 73.7 |
| clock 0.768 MHz | -73.8 | 73.5 |
| 32x switches | -74.9 | 74.3 |
| OTA core 160 um | -77.0 | 76.7 |
| 32x switches + 160 um | -75.4 | 75.1 |
| every transmission gate ideal (500 ohm) | -73.8 | 73.6 |
| both OTAs ideal (gain 117, soft limit +-0.9 V) | -85.9 | 81.1 |
| OTAs and switches ideal | -90.4 | 84.3 |
The two ideal-OTA jobs aborted in dsm2-hd2c (zero-impedance source in a capacitor loop); dsm2-hd2d repeated them after sim/dsm2_sc.py put 1 kohm + 50 fF behind the ideal amplifier and 5 fF on its input.

## 3. More DC gain does not remove it (dsm2-hd2e)
| OTA (core W, L) | gain at vcm (peak) | HD2 (dBc) | strict (dB) | SNDR without HD2 (dB) | mean Idd (uA) |
|---|---|---|---|---|---|
| control (80, 0.5) | peak about 95 (static table) | -74.1 | 73.7 | about 86 | |
| L1_W80 | 186 (198) | -77.5 | 77.0 | 86.8 | 338 |
| L1_W160 | 179 (198) | -76.3 | 75.9 | 86.8 | 677 |
| L15_W240 | 231 (245) | -76.4 | 75.7 | 84.2 | 720 |
| L2_W320 | 249 (279) | -78.1 | 77.6 | 86.8 | |
Gain rises by 2x to 2.6x and HD2 moves by 2 to 4 dB. L1_W80 gets nearly all of it (0.6 dB below L2_W320 at a quarter of the area and half the quiescent current: 187 against 412 uA).
(The "gain 117" quoted earlier for the control OTA is the gain of the ideal model, not a measurement of the real one.)

## 4. The static transfer curve is the cause (dsm2-hd2f)
The OTA was replaced by an ideal, memoryless copy of its own DC curve (sim/ota_table.py, 0.1 mV steps, out - vcm against v(g) - vcm), behind the same 1 kohm / 50 fF network as the ideal-OTA runs.
| run | HD2 (dBc) | strict (dB) |
|---|---|---|
| control, real | -74.1 | 73.7 |
| tbl_c (control curve) | -74.6 | 74.3 |
| L1_W80, real | -77.5 | 77.0 |
| tbl_l1 (L1_W80 curve) | -77.5 | 76.5 |
The curve alone reproduces the real HD2, so capacitances, loading and dynamics are not the cause. The curve is strongly asymmetric around vcm: gain against the output offset from vcm
| output - vcm | -0.4 V | -0.3 V | -0.1 V | 0 | +0.1 V | +0.2 V | +0.3 V |
|---|---|---|---|---|---|---|---|
| control gain | 44 | 64 | 86 | 92 | 94 | 95 (peak) | 93 |
| L1_W80 gain | 54 | 109 | 170 | 187 | 196 | 199 (peak) | 197 |
The peak lies 0.17 to 0.22 V above vcm and the gain collapses below it. The first integrator swings +-0.36 V (1.2 Vref), so it crosses the falling side every cycle. A longer channel lifts the whole curve but not its shape.

## 5. L1_W80 at four corners (dsm2-hd2f, real OTA, same loop)
| corner | strict SNDR (dB) | ENOB | HD2 (dBc) | mean Idd (uA) |
|---|---|---|---|---|
| tt/27 | 82.2 | 13.4 | -86.4 | 149 |
| tt/-40 | 79.0 | 12.8 | -80.0 | 47 |
| ss/125 (1.62 V) | 78.5 | 12.8 | -79.4 | 110 |
| ss/-40 (1.62 V) | no result | | | 0 |
ss/-40 reported "complete" but the loop is dead from the first cycle (raw files in results/hd2/hd2f): both integrator outputs sit at the ground rail (out1 -1 to +25 mV, out2 -9 to +2 mV; fraction of cycles within 0.15 V of the low rail 1.0), the vcm replica is up at 0.548 V,
the comparator output q is at the supply (1.62 V) in every cycle (bit stream all +1) and the DAC feeds +Vref continuously; mean supply current 0.35 uA. With the OTA output at the rail its gain is zero, so the loop cannot leave that state: it is absorbing. The simulation is complete (8322 clocks), so it is not a solver stop.
What put it there is not shown. The loop has no reset (the integrator input nodes float, 10 GOhm leak), so the start depends on the initial DC state. The L1_W80 OTA is more sensitive: the input window in which the OTA output stays within +-0.3 V of vcm is 2.7 mV wide (static curve at ss/-40, 1.62 V) against 4.9 mV for the L 0.5 OTA, but it is equally narrow at tt/-40 (2.6 mV), where the loop runs, so the width alone does not explain it.
Consequence for the layout: a dead start-up state is a design risk, not only a simulation detail. Decide before the OTA layout is frozen whether to add a reset (a switch across Ci that is closed for a few clocks after power-up) and test the start from several initial conditions at ss/-40 and ss/125.
The tt/125 point is 77.0 dB (section 3). The three working corners are 4 to 8 dB above 74 dB at 0.15 V, one seed.

## 6. What it means
- Do not claim "12-bit" without stating the corner, the amplitude (half-scale here) and the one-seed caveat; ss/-40 has no valid result for L1_W80.
- L1_W80 (L 1.0, W 80) is the candidate OTA; a larger OTA buys under 1 dB more. Layout of the OTA core should not be frozen before the points below.
- Untested levers for the remaining 8 dB to the ideal OTA: (1) a smaller first-integrator output swing (larger ci1), so the signal stays on the flat part of the curve; (2) moving the output operating point towards the gain peak
  (about +0.2 V above vcm); (3) a different topology (cascode or gain-boosted inverter, or a differential loop, which should cancel even-order terms; a pseudo-differential loop: it fails without common-mode control, section 8, and works with strong common-mode feedback, section 9). (4) L1_W80 at 0.2 and 0.25 V amplitude, to see the real full-scale cost.
Workflows: dsm2-hd2, hd2b, hd2c, hd2d, hd2e, hd2f. Files: sim/dsm2_sc.py (options ideal_sw, ideal_ota, OTA_TBL), sim/ota_table.py.

## 7. Related: 1.8 V first-order tile at -40 C (pex-vcmlong, N = 8192, extracted layout with the vcm capacitor)
Tone 1750 Hz (bin 14 at N = 8192, the old bin 7), -40 C, three amplitudes, one run each:
| input | SNDR (dB) | HD2 (dBc) | HD2 above local floor | in-band error re the 0.2 V signal |
|---|---|---|---|---|
| 0.2 V | 42.8 | -51.7 | 0.1 dB | -42.1 dB |
| 0.1 V | 49.4 | -53.8 | 7.3 dB | -56.1 dB |
| 0.05 V | 37.1 | -46.6 | 0.5 dB | -48.5 dB |
The error is spread over the band (largest single bin -54 dB against a total of -42 dB), not a spur, and it is neither fixed in absolute level nor falling 6 dB per halving: the in-band error is non-monotonic in amplitude.
The same two conditions at N = 4096 gave 41.2 dB (0.1 V) and 28.7 dB (0.05 V): one tone and amplitude moves by 8 dB between records. So the cold low tones are a raised, run-dependent in-band floor, not a clean second harmonic;
the mechanism is not identified (the OTA current of the self-biased inverter collapses when cold, which is a hypothesis, not tested on this tile).

## Where the data are
results/hd2/hd2 ... hd2f: the summary tables of each workflow (summary.md) and, where available, the per-run json, bit stream and OTA gain files. The hd2 and hd2b runs are kept as summaries only; hd2f has the raw files of all six jobs (json, bit stream, waveform, and the OTA table for tbl_c and tbl_l1).
The two aborted ideal-OTA jobs of dsm2-hd2c are kept as *_ABORTED.json (they are not results). The pseudo-differential loop (sim/dsm2_fd.py, run by sim/run_dsm2_fd.py; workflows dsm2-fd, dsm2-fd2, dsm2-fd3) has its summaries in results/hd2/fd, fd2 and fd3 (fd3 summary only).

## 8. Pseudo-differential loop without common-mode feedback (dsm2-fd, 26 Dec): worse, and not a valid test of the idea
Two copies of the inverter-OTA loop with +vin / -vin and +Vref / -Vref, latch on out2p against out2n, one vcm replica and one 50 pF; no CMFB; tt/125, bin 7, 0.15 V per side, N = 8192, seed 1, independent kT/C on both sides.
| run | strict SNDR (dB) | HD2 (dBc) | SNDR without HD2 (dB) | bin 1 (dBc) | Idd (uA) |
|---|---|---|---|---|---|
| se_ctrl (single-ended control, same run) | 73.7 | -74.1 | 83.9 | -94.2 | 628 |
| fd_match | 52.7 | -56.8 | 54.9 | -74.1 | 906 |
| fd_mmcs1 (Cs 1 % larger on one side) | 56.0 | -59.4 | 58.7 | -73.4 | 905 |
| fd_mmcs3 (3 %) | 50.0 | -51.0 | 56.9 | -70.6 | 909 |
| fd_mmota2 (OTA 2 % wider) | 53.0 | -55.6 | 56.5 | -69.5 | 920 |
| fd_mmref1 (Vref 1 % larger) | 48.8 | -49.6 | 56.6 | -78.4 | 906 |
| fd_ss40_b7 (ss, -40 C) | 57.0 | -65.4 | 57.7 | -73.5 | 77 |
| fd_tt27_b9 (tt, 27 C, bin 9) | 57.5 | -53.0 | nan | -78.8 | 415 |
The control reproduces 73.7 dB / -74.1 dBc, so the harness is the same. The matched differential loop is 21 dB worse, and its SNDR without HD2 (54.9 against 83.9 dB) shows the loss is not the second harmonic: with matched halves HD2 should be far below the single-ended value.
The waveforms show why: in fd_match the second-integrator output sits within 0.15 V of the ground rail in 64 % of the cycles (first integrator 10 %), the common mode of the two sides runs away because nothing controls it (each inverter only has its 10 GOhm self-bias leak), and the OTAs lose their gain at the rail.
ss/-40 here does run (57.0 dB, 77 uA), unlike the single-ended L1_W80 case, but at the same low level.
So this run does not say whether a differential loop removes the HD2. It says a differential version needs a working common-mode control (a CMFB or a common-mode reset), and its extra cost is real: 906 against 628 uA with the same OTA core. A fair test needs the CM problem solved first (for example a reset or CM-precharge phase, or an ideal CMFB in the model).

## 9. Common-mode feedback fixes it (dsm2-fd2, dsm2-fd3, 26 to 27 Dec): the differential loop cancels the second harmonic
Why section 8 failed, from the waveforms of a local run: the two sides each behave like the single-ended loop, but the loop only senses their difference. A common-mode offset (out1 averages about 0.1 V below vcm) is integrated by the second integrator with nothing to push back, and both out2p and out2n settle near 0.2 V, on the ground rail. The bit stream cannot correct the common mode, because a bit moves the two sides in opposite directions.
The model got a BEHAVIOURAL common-mode feedback (option `cmfb = gm` in sim/dsm2_fd.py): current gm x ((v_p + v_n)/2 - vcm) drained from both outputs of each integrator. It is noiseless and has no area or power; it is a stand-in for a circuit, not a circuit. gm = 1 mS is as strong as 1 kohm to vcm for the common mode.
| cmfb gm (S) | strict SNDR (dB) | HD2 (dBc) | out2 on the low rail |
|---|---|---|---|
| 0 (section 8) | 52.7 | -56.8 | 64 % of cycles |
| 5e-5 | 54.8 | -60.0 | 61 % |
| 2e-4 | 62.5 | -68.6 | 51 % |
| 3e-4 | 64.7 | -76.1 | |
| 1e-3 | 86.8 | -94.6 | 0 % |
With gm = 1 mS (tt/125 unless stated, tone bin 7, 0.15 V per side, N = 8192, kT/C on both sides + 100 uV reference noise, seed 1):
| run | strict SNDR (dB) | HD2 (dBc) | SNDR without HD2 (dB) | Idd (uA) |
|---|---|---|---|---|
| single-ended control | 73.7 | -74.1 | 83.9 | 628 |
| matched | 86.8 | -94.6 | 87.5 | 1079 |
| ss/125 | 86.2 | -95.2 | 86.8 | 849 |
| ss/-40 (dead single-ended with L1_W80) | 86.8 | -92.2 | 88.2 | 90 |
| tt/-40 | 83.9 | -90.1 | 85.1 | 154 |
| tt/27, tone bin 9 | 84.9 | -94.4 | 85.4 | 486 |
| Cs +1 % on the n side | 86.5 | -88.9 | 90.2 | 1079 |
| Cs +3 % | 83.9 | -91.3 | 84.8 | 1079 |
| OTA cores +2 % on the n side | 85.0 | -88.6 | 87.5 | 1098 |
| Vref +1 % on the n side | 84.1 | -92.6 | 84.8 | 1079 |
| input 0.25 V, differential | 91.8 | -100.4 | 92.5 | 1079 |
| input 0.25 V, single-ended | 69.1 | -69.2 | 89.1 | 628 |
Reading: HD2 is at or below -88.6 dBc in every differential run (15 to 20 dB below single-ended); the loop starts and runs at ss/-40; 1 to 3 % mismatch, one parameter at a time, costs 0 to 3 dB; at 0.25 V the single-ended loop falls to 69.1 dB and the differential one gives 91.8 dB.
Caveats: the feedback is ideal and its strength matters (3e-4 S is not enough), so a real circuit has to be strong and fast, and its noise, power and area are not known. Supply current is 1.7x at tt/125 (1079 against 628 uA) and the area about twice. Mismatch is deterministic and one parameter at a time, not Monte Carlo. One seed per run. In fd2 and fd3 the first solver attempt stopped early in some jobs and the retry completed them (records complete). The layout done so far (layout_pointD) is single-ended.
Do I need a true tail-coupled differential pair? Not for the cancellation: it comes from the symmetry of two matched halves. A true pair would give common-mode input rejection but still needs its own common-mode feedback, and it uses supply headroom and gives less gm per uA than an inverter (expectations, not simulated). The next step is a real common-mode feedback (a switched-capacitor sense of (out_p + out_n)/2 acting on the header or footer current of both inverters), simulated against the behavioural one.
Details and the full tables: docs/FD_FINDING.md; data in results/hd2/fd, fd2, fd3.
