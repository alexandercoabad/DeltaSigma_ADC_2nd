# clkgen_sc: standard-cell clock generator (sky130_fd_sc_hd, 1.8 V), simulation only

Same topology and node names as `analog/cells.py clockgen()` (cross-coupled NOR non-overlap core, late phase p1 = p1a delayed, comparator clock cc = p1a AND delayed p1a), built from `sky130_fd_sc_hd` cells:
NOR2_2 core, `dlygate4sd3_1` chains (gap 8, early 8, comparator 48 cells), INV_4 -> INV_16 -> INV_16 phase drivers, NAND2_2 + INV_4 for cc.
No MIM capacitors and no long-L devices. Not laid out yet; layout would come from the same LibreLane flow as the decimator.

Cell netlists: `mklib.py` converts the PDK `.cdl` files (github.com/google/skywater-pdk-libs-sky130_fd_sc_hd, `cells/*/*.cdl`) into `sclib.spice` (device models `sky130_fd_pr__*`). `dly.py` measures single-cell delays.
Bench: the unchanged `analog/tb_clk.py` (switch loads of the 3.3 V bench: 8/24 um TGs, 100 fF) with `cells.clockgen` replaced. Run: `SC=$PWD/layout/clkgen_sc REPO=$PWD python3 layout/clkgen_sc/tb_sc.py tt 27 1.8`, all conditions with `runall.sh` (about 100 s each).

Edge timing (ns), `results/edge_timing_table.txt`; dt1 = p2 fall to p1a rise, dt2 = p1 fall to p2 rise, early = p1a fall to p1 fall, cc = comparator clock rise after p2 fall:

| corner / temp / VDD | dt1 | dt2 | early | cc | avg I (uA) |
|---|---|---|---|---|---|
| tt 27 / 1.80 | 3.14 | 3.15 | 3.09 | 20.7 | 30.6 |
| ss 125 / 1.62 | 6.22 | 6.21 | 6.12 | 38.8 | 15.0 |
| ss -40 / 1.62 | 5.97 | 6.10 | 5.83 | 36.4 | 14.9 |
| ss 125 / 1.80 | 4.82 | 4.85 | 4.74 | 30.3 | 21.5 |
| ff -40 / 1.98 | 2.04 | 2.05 | 2.02 | 14.2 | 53.5 |
| ff -40 / 1.80 | 2.48 | 2.50 | 2.45 | 17.6 | 39.5 |
| ff 125 / 1.98 | 2.18 | 2.17 | 2.14 | 14.8 | 52.1 |
| sf 27 / 1.80 | 3.88 | 3.90 | 3.79 | 25.2 | 27.8 |
| fs 27 / 1.80 | 2.88 | 2.88 | 2.83 | 19.0 | 30.5 |

All margins positive; the smallest dead time is 2.0 ns (ff). p vs pb skew at most 0.09 ns. The cc delay (14 to 39 ns) is below the half period (488 ns); cc falls at least 4.0 ns before p2 rises.

**Not covered:** no layout and no wiring capacitance or resistance (the custom generator's wiring added 30 to 38 % to its delays); loads are the 3.3 V bench loads (8/24 um TGs), not the 1.8 V tg_1v8 sizes; no modulator loop (SNDR) run with this clock yet; no mismatch or jitter; temperature/VDD corners are the 9 above, single runs; the gap/early lengths (8 cells, 3 ns at TT) are a choice, not derived from a requirement, and the original custom design had about 7 ns.
Supply current is not comparable with the 3.3 V figure in `layout/clkgen/README.md` (different supply and loads).
