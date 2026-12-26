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
The common mode is still held (output CM at zero differential input +33 to -5 mV at ss/-40, +20 to -27 mV at tt/125). Default is now cm_rs = 5 Mohm, cmfb_w = 10 um; dsm2-fd4 was rewritten (15 jobs, includes the old 500 kohm at ss/-40 for a direct confirmation in the loop and 1 / 20 Mohm variants).
A larger resistor makes the common-mode loop slower (5 Mohm x about 100 fF is about 0.5 us, about one clock); whether that is fast enough for start-up and charge-injection transients is what the loop runs (fd4) must show. A 400-clock smoke run at 5 Mohm had not finished when this was written; the earlier smoke run at 500 kohm was alive.
