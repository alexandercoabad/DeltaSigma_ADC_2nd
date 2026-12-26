# Differential inverter OTA with a real common-mode feedback (27 Dec 2026) - what was built, how to run it

Why: `docs/FD_FINDING.md` showed a differential loop clears 12 bits with margin, but only with a BEHAVIOURAL 1 mS current source as common-mode feedback (CMFB). This adds a circuit version.

## Circuit (sim/dsm2_fd.py, options cmfb_w, cm_rs, cm_c)
Per integrator output pair: two `cm_rs` resistors (default 500 kohm) from out_p and out_n to a sense node (with `cm_c` 20 fF to ground); the sense node is the input of two self-biased inverters (a copy of the vcm replica geometry
scaled to `cmfb_w` um, header and footer scaled with it, so the trip point equals the replica's), one driving out_p and one out_n. For a common-mode error the inverters push both outputs back towards vcm (negative loop);
for the differential signal the sense node does not move, so they only add their output conductance and the resistors a 1 Mohm load between the two outputs.

## Static screen (sim/fdota_dc.py, workflow dsm2-fdota, seconds per case)
Local run (and the GitHub run of dsm2-fdota, which is identical), L 1.0 / W 80 OTA, tt/125, 500 kohm, three input common modes (-8, -5, -2 mV re vcm):
- Without CMFB the output common mode runs from -411 to +491 mV over those input common modes (the loop cannot work).
- With cmfb_w 10 / 20 / 40 um the common mode at zero differential input is between +20 and -27 / +10 and -14 / +1 and -11 mV for those input common modes; over the whole +-30 mV differential sweep its maximum rises to +92 / +48 / +20 mV. The differential gain peak falls from 174 (no CMFB) to 145 / 132 / 112 (loading).
- Fed into the behavioural loop (sim/bm_static.py, ideal switches and comparator, no noise) the differential curve gives HD2 -93 to -110 dBc over all the cases (the weakest are ss/-40 and the L 0.5 OTA at -2 mV) against -76.7 dBc for the single-ended curve. With the OTA widths 2 % and 5 % apart: -97 to -108 dBc.
- The behavioural loop reproduces the transistor-level single-ended numbers within 1 dB (control curve -74.2 dBc here against -74.1; L1_W80 curve -76.6 against -77.5), so it is a fair screen, not a result.
- ss/-40 at 1.62 V: the OTA gain peak with the CMFB is only 28 (versus 130 at ss/125): the CMFB inverters load an OTA that is already weak there. Look at it in dsm2-fd4 (fd4_ssm40) before trusting the screen.
- A 400-clock transistor-level smoke run (tt/125, w20) is alive: no rail, out1/out2 swing 1.03 / 0.66 Vref (single-ended 1.07 / 0.78), mean supply current 809 uA.

## Transistor-level closed loop (workflow dsm2-fd4, 13 jobs, 1 to 3 h each)
CMFB width sweep (10 / 20 / 40 um), the L 0.5 OTA for comparison with fd3, corners (ss/125 and ss/-40 at 1.62 V, tt/-40, tt/27 bin 9), mismatch (OTA +2 %, Cs +3 %, Vref +1 %) and 0.25 V input with the single-ended control.
Compare with the single-ended L1_W80 (77.0 dB, -77.5 dBc at tt/125) and with fd3 (behavioural CMFB, 86.8 dB, -94.6 dBc).

## Not covered
CMFB device noise, area and layout, Monte Carlo mismatch, the CM loop's settling against the clock (checked only by the loop run), and the dead start-up seen single-ended at ss/-40 is not shown to be cured (it is a separate question: a reset).
Note: the earlier dsm2-fd3 corner runs (ss/125, ss/-40) used the default 1.8 V supply, not 1.62 V.

## Where the raw files are after a run
`dsm2-fd4`: the artifact `fd4-ALL-RAW` holds the files of all 13 jobs together (json, `_bits.npy`, `_P.npy`, `_wave.npz`, logs): download it once, it is one zip. `fd4-summary` is the table; each job's own artifact `fd4-<case>` is still there.
`dsm2-fdota`: the artifact `fdota` holds everything of the run (per-case json, logs, the static curves `*_vc*.txt`, `summary.md`).
To do the same in another workflow, replace its collect job by the one in `dsm2-fd4.yml` (download with `pattern: <prefix>-*` and `merge-multiple: true`, then upload the folder).

## First GitHub result and the change it caused (27 Dec)
The first dsm2-fdota run (identical to the local run) showed that at ss/-40 C, 1.62 V the differential gain peak is 28 for every CMFB width (2, 5, 10, 20 um) against 241 without the CMFB: the loss is not the inverters but the 500 kohm sense resistors (1 Mohm across the pair),
because the OTA's output resistance there is far above 1 Mohm. Local check of the cure (L 1.0, cmfb_w 10, tt/125 and ss/-40; three input common modes):
| cm_rs | ss/-40 gain peak | ss/-40 HD2 in the behavioural loop (dBc) | tt/125 gain peak |
|---|---|---|---|
| 500 kohm | 29 | -93 to -98 | 145 |
| 2 Mohm | 80 | -102 | |
| 5 Mohm | 124 | -102 to -105 | 164 |
| 20 Mohm | 171 | -101 to -103 | 165 |
The common mode is still held (output CM at zero differential input +33 to -5 mV at ss/-40, +20 to -27 mV at tt/125). Default is now cm_rs = 5 Mohm (width stays 20 um, see below); dsm2-fd4 was rewritten.
A larger resistor makes the common-mode loop slower (5 Mohm x about 100 fF is about 0.5 us, about one clock); whether that is fast enough for start-up and charge-injection transients is what the loop runs (fd4) must show. 

## First transistor-level results (dsm2-fd4 version 1: 500 kohm sense resistors, 27 Dec; raw files in results/hd2/fd4_v1/)
tt/125 unless stated, bin 7, 0.15 V, N = 8192; the CMFB width is 20 um except fd4_w10. Ten of the thirteen jobs gave files; fd4_w20 (the main case), fd4_w40 and fd4_mmcs3 did not.
| run | strict SNDR (dB) | HD2 (dBc) | Idd (uA) | note |
|---|---|---|---|---|
| fd4_w10 (10 um) | 72.7 | -77.6 | 751 | out2 on the low rail in 28 % of the cycles: too weak a CMFB in the loop |
| fd4_L05_w20 (L 0.5) | 85.6 | -92.8 | 1499 | fd3 behavioural 1 mS: 86.8 / -94.6 |
| fd4_ss125 | 87.0 | -96.4 | 274 | fd3 (1.8 V): 86.2 / -95.2 |
| fd4_ssm40 (1.62 V) | 83.1 | -88.4 | 11 | fd3 (1.8 V): 86.8 / -92.2; single-ended L1_W80 dead |
| fd4_ttm40 | 87.3 | -92.2 | 119 | fd3: 83.9 / -90.1 |
| fd4_tt27_b9 | 84.3 | -101.0 | 370 | fd3: 84.9 / -94.4 |
| fd4_mmota2 | 83.0 | -88.3 | 807 | fd3: 85.0 / -88.6 |
| fd4_mmref1 | 86.4 | -94.6 | 809 | fd3: 84.1 / -92.6 |
| fd4_a25 (0.25 V) | 91.0 | -98.5 | 808 | single-ended control with the same OTA: 71.2 / -71.3 (338 uA) |
Reading: with a 20 um CMFB the real circuit reproduces the behavioural stand-in to within about 1 to 4 dB at every corner and mismatch case that ran, HD2 stays at -88 to -101 dBc against -71 to -77 dBc single-ended, and the loop survives ss/-40 (1.62 V), where the single-ended L 1.0 loop is dead. 10 um is too weak in the loop although the static screen looked adequate: the static screen cannot show the charge-injection disturbance, so a width needs a loop run.
The price is current: 808 uA at the 0.25 V case against 338 uA single-ended with the same OTA (about 2.4x; the L 0.5 version 1499 uA), more than the 1.7x of the behavioural stand-in in fd3. Version 2 of dsm2-fd4 (5 Mohm) must show that the larger resistor keeps this and that it fixes the gain at ss/-40.
