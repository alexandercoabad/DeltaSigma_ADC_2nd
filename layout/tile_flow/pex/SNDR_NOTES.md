# Tile SNDR on the extracted netlist (28-29 Nov 2026)
Netlist `tile_pex_pruned.spice` (modulator only, wiring C, no wire R, 1843 fF). Testbench `tb_top_sndr.py`: A = 0.4 V, vref 0.8 V, 1.024 MHz, N = 4096 + 64 start-up clocks, fin = 7 bins = 1.75 kHz, Hann window, band 0..4 kHz (OSR 128).

## Why the first attempt stopped at 80 us
Reproduced with `diag_stall.py`: with no resistive path on the integrator input node `g`, ngspice stops at 80.5689 us (clock fall of cycle 82, "Timestep too small", about 30 min of wall time spent before it gives up).
With `Rleak out g 1e10` (the 10 Gohm of the SMACD testbench) the same run passes (90 us in 68 s). Two simulations at once were about 5x slower than one each on the 2-vCPU machine, so the runs go one at a time.
This is a testbench choice, not a layout change: the tile has no bias element. 10 Gohm x 0.9 pF is a 9 ms time constant, far longer than the 1 us clock, so it does not load the loop. A fully floating `g` is physically a node set by leakage and charge injection; ngspice cannot integrate it over thousands of clocks, so the SNDR number is for "g held by a 10 Gohm leak", the same condition as the SMACD figures.

## Results
tt, 27 C, 3.3 V, `pexp` (with junction areas): **56.39 dB** (Hann, +-2 bins, band 16 bins = 4 kHz), 57.41 dB with +-3 bins, 56.89 dB with Blackman +-3; bit density 0.4976; peak at bin 7. Files `results/top_sndr_pexp_tt_r1e10.json`, `results/top_bits_pexp_tt_r1e10.txt` (4096 bits), `results/spectrum_pexp_tt.png`. Ran 22:26 to 23:17 (51 min).
tt, `pexn` (without junction areas): **58.84 dB** (Hann +-2), 58.89 dB (+-3), 59.15 dB (Blackman +-3); density 0.4976. Files `results/*pexn_tt*`, `results/spectrum_tt_pair.png`.
Matched pair: 56.39 / 58.84 dB, a 2.4 dB difference from the junction-area assignment alone (as in layout/top_compact/pex/README.md, +-2 dB); quote the tile as 57.6 +- 1.2 dB or give both. Analysis choices move each number by up to 1 dB. The earlier layout's matched pair was 60.2 (areas) / 56.7 dB (no areas), so the two layouts agree within that spread.
ss, 125 C, 3.0 V, pexp: 51.68 dB (density 0.4968); earlier layout 51.76 dB. Matched pexn control (30 Nov, 10 GOhm, method=gear): 56.25 dB (density 0.4956).
ff, -40 C, 3.6 V, pexp (time step T/100): 58.60 dB (density 0.499); earlier layout 58.61 dB. Matched pexn control (30 Nov, 10 GOhm, T/100, trtol=3 because default and gear stalled at 0.33 and 2.1-2.8 ms): 55.23 dB (density 0.499).
Reminder from the earlier work (layout/top_compact/pex/README.md): the loop SNDR depends on the junction-area assignment of the extraction by about +-2 dB, so `pexp` and `pexn` are reported together.

## No-resistor runs (30 Nov)
Tile pexp, TT, no out-g resistor, same bench as the 10 GOhm runs.
- default solver: stalls at 80.6 us (timestep too small).
- `SOLVEROPT="trtol=3"`: 2931 of 4160 clocks, out stays 1.0-2.15 V, no drift, then stalls (partial data: results/noleak_trtol3_partial_out.txt).
- `SOLVEROPT="method=gear"`: all 4160 clocks, SNDR 59.51 dB, density 0.4976 (full-size tile; results_fullsize_tile/top_sndr_pexp_tt_noleak_gear.json). Single run; the spread between runs is several dB.
An older run with a 1e13 leak held g at 1.624-1.634 V up to its stall at 3.46 ms. Conclusion: the stall is numerical. Silicon leakage on the node is not modelled.

## Supply ripple on the tile (30 Nov)
`tb_tile_quality.py psrr`, no resistor, `method=gear`: 50 mV peak, 2.75 kHz on vdda. **Half-size tile (19 Dec 2026, `results/tilequality_psrr.json`):** ripple tone -64.33 dBFS, PSRR 40.2 dB (0.488 mV input-referred), SNDR 62.88 dB in the same run. Full-size tile (`results_fullsize_tile/quality/`): -64.58 dBFS, 40.5 dB (0.474 mV), 62.3 dB. Single runs. Previous floorplan: about 39 dB.

## Tile level sweep (30 Nov, no resistor, method=gear, single runs)
**Half-size tile (`results/tilequality_lvl_*.json`): -3 dBFS 61.19 dB; -20 dBFS 38.25 dB; -40 dBFS 8.15 dB (signal -41.78 dBFS).** Full-size tile: 62.55 / 39.41 / 8.47 dB (signal -41.84 dBFS). Earlier floorplan: 61.4 / 44.6 / 14.7 dB.

## Tile INL, all 17 points (30 Nov)
Levels 16, 18, 22 (not converging at the default solver) ran with method=gear, 10 GOhm leak: full-size tile: gain error -0.66 %, max |INL| 2.26 LSB10 (resolution 2 LSB10). Half-size tile (`../pex_rc/results/inl_tile_pexp_tt_level_*.json`, recomputed with `plot_paper_fig_tile.py`): gain error -0.65 %, max |INL| 2.45 LSB10.

## Idle tone on the tile (30 Nov)
`tb_tile_quality.py idle_dc` (+3.2 mV DC, no resistor, method=gear): density exactly 0.500, in-band power -223 dBFS, nothing in 0-10 kHz: the loop locks into 0101. Earlier floorplan showed a tone near 5 kHz (-42 dBFS). One input only; other small DC values not run.

## Leak sensitivity (30 Nov; leak_sens.py, 400 clocks, T/25)
out-g leak 1e12 and 1e14 ohm: the first 400 bits are identical to the 1e10 run (0 differences). The `g_V`/`out_V` fields in the json hold v(out) and the time column (wrdata column mix-up); only the bit comparison is used.

## Level-shifter gate loads (30 Nov)
gate_loads/tile_pex_with_shifters.spice: the tile modulator netlist plus the extracted thick-oxide level shifter (levelshift_ext.spice) on q and on clk, 1.8 V rail, assumed 5 fF (q) and 30 fF (clk) on the shifter outputs. Full 4160-clock run, no resistor, method=gear: 59.51 dB, all 4096 bits identical to the unloaded run. The bench clock is an ideal source, so the clock load has no effect there; the decimator's own wiring and clock tree beyond the assumed capacitances are not modelled.

## Wire-resistance statistic (1-2 Dec)
See layout/tile2x2/pex_rc/wr_stat/README.md: 8 paired tones, mean rcs - rcs0 = +1.57 dB (SE 1.34, 95 % interval -1.6 to +4.8 dB).

## Source impedance and sf/fs/110 C on the tile (zc_final, 1-2 Dec)
See CORNERS_SOURCE_Z.md: sf 50.08, fs 51.73, tt 110 C 47.77 dB (lowest of all tile runs; matched pexn control 46.53 dB with Gear, 2 Dec); 1 and 10 kOhm in series with vin/vrp/vrn 55.73 and 61.09 dB (Gear; matched Gear baseline at ideal sources 59.00 dB, 2 Dec). Single runs.

## Half-size tile, third extra-tests batch (20 Dec 2026, GitHub Actions, single runs)
| case | pexp (junction areas) | pexn (no areas) |
|---|---|---|
| ss 125 C 3.0 V, bin 5 | 48.39 dB | 44.33 dB |
| bin 7 (1.75 kHz) | 51.15 | 43.77 |
| bin 8 | 51.67 | 45.40 |
| bin 10 | 61.93 | 58.27 (Gear) |
| bin 13 | 62.87 | 60.16 |
| mean | 55.2 (SD 6.7) | 50.4 (SD 8.1) |
Paired difference (areas minus none): +4.06, +7.38, +6.27, +3.66, +2.71 dB, mean +4.8, SE 0.9. SS is tone dependent (12 dB across tones); the area assignment lifts every tone.
tt 110 C without junction areas: 46.56 dB (`top_sndr_pexn_tt_r1e10_110C_gear.json`), against 48.02 dB with areas. 3.0 V at reltol 1e-4 (case `vdd30g`, Gear) failed again ('ngspice stopped early at 1.2 ms of 4.1 ms'); the 3.0 V figure remains 60.50 dB at reltol 1e-3.
Gate-level (`gl/result.txt`, case `tile_gl`): 4098 cycles, 0 mismatches against RTL, 32 codes identical to the Python CIC2 model, 54.8 dB.
Pin resistance (`pex_rc/results/pinres_half_pins.txt`): ua[2] 118-219 ohm, ua[3] 18-1062, ua[4] 335-825, ua[5] 63-696 (25 terminals; full-size 45 terminals, 67-687), ua[0,1,6,7] single terminal, not output. Worst paths (`pex_rc/results/net_res_tile_half.txt`): ua[4] 1298 ohm, ua[3] 1260, ua[5] 886, OTA input net 318; unchanged from full-size for the signal nets. 3.0 V at reltol 1e-4 failed a third time (stopped at 1.2 ms of 4.1 ms); no further attempts planned. Supply stripe (second run, `pinres_half_supply.txt`): OTA 98.5 ohm on VAPWR and 49.6 ohm on VGND, 24 + 12 mV at 243 uA; vcm 7 + 8 mV, clkgen 4 + 4 mV, comparator 0.5 + 0.6 mV. The first run crashed (klayout under `python3 -I`); fixed in `extra_test.sh`.
