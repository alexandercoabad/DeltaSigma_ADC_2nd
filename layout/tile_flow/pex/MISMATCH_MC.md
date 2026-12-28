# Whole-loop mismatch Monte Carlo of the extracted tile (two sets)

Set A (assumed Pelgrom offsets) comes first; set B (the PDK per-device model) is at the end.

8 runs (`run_mm_queue.sh`, seeds 1-8; netlist built by `mm_netlist.py`), extracted tile `tile_pex_pruned.spice`, tt, 27 C, 3.3 V, 4096 points, 0.4 V peak at bin 7, no resistor, `method=gear` (same setup as the 59.51 dB run, `results/top_sndr_pexp_tt_noleak_gear.json`).

**Mismatch used (an assumption, not PDK data).** Every one of the 253 thick-oxide transistors gets a series DC source at its gate, drawn from N(0, (20 mV um / sqrt(W L))^2) with W, L as written in the netlist (rms 11.2 mV over the tile, worst about 37 mV, small comparator devices the largest); every one of the 16 MIM unit caps gets a width scaled by N(1, 0.01^2). The PDK models give this device type no usable per-instance mismatch in ngspice (the sample is a single global parameter); the earlier comparator study (`dsm1/README.md`, 78 runs, PDK per-device model through model copies) gave sigma 13.0 mV for the comparator offset, the same size as the assumed offsets here.

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| SNDR (dB) | 57.03 | 58.84 | 57.46 | 59.28 | 59.11 | 59.77 | 60.23 | 54.94 |

Mean 58.33 dB, standard deviation 1.75 dB, range 54.94 to 60.23; no-mismatch run 59.51 dB. All runs completed, mean bit density 0.494 to 0.499. For comparison the ideal loop alone varies with a standard deviation of 2.7 dB from run to run (52 to 66 dB, `tools/mc_ideal.py`), so these eight runs show no mismatch-induced loss that this sample size can resolve. They do not exclude a loss of a few dB.

**Limits.** 8 samples; assumed Pelgrom coefficient and capacitor sigma; gate offsets only (no current-factor or oxide-thickness variation, no resistor mismatch, no systematic gradients); one corner. Not a measurement.

## Set B: the PDK's own per-device mismatch model (10-11 Dec 2026)

`mm_pdk_netlist.py` and `run_mm_pdk_queue.sh` (seeds 101-108): `analog/mismatch.py` makes a copy of the PDK model tree in which the four mismatch samples (`toxe`, `vth0`, `voff`, `nfactor`) are instance parameters, and every one of the 253 thick-oxide transistors draws its own N(0,1) values; the MIM unit caps get sigma(C)/C = 0.028/sqrt(area in um2) as stated by the PDK (0.126 % for the 22.2 um units). Same setup otherwise as set A (tt, 27 C, 3.3 V, 4096 points, no resistor, `method=gear`).

| seed | 101 | 102 | 103 | 104 | 105 | 106 | 107* | 108 |
|---|---|---|---|---|---|---|---|---|
| SNDR (dB) | 55.91 | 60.94 | 56.66 | 58.97 | 58.89 | 56.60 | 59.02 | 52.76 |

Mean 57.47 dB, standard deviation 2.53 dB, range 52.76 to 60.94; no-mismatch run 59.51 dB (`results/mmpdk_summary.json`). *Seed 107 stalled at 2.53 ms with `method=gear` (the numerical stall known from the no-resistor runs) and was rerun with `method=gear trtol=3`; the other seven used `method=gear`.
The mean is 2.0 dB below the single no-mismatch run, but the ideal loop alone varies by 2.7 dB (standard deviation) between runs (`tools/mc_ideal.py`), so the standard error of the mean of 8 runs is about 0.9 dB: a loss of about 2 dB is possible but not demonstrated. Both sets together (16 runs) have a mean of 57.9 dB.
Running two ngspice jobs at once on this machine slowed each by about a factor of three; seed 101 ran next to another job and took 4 h 14 min, the others about 1 h each.

**Limits.** 8 samples, one corner, local mismatch only (no global process variation, no systematic gradients, no resistor mismatch), not a measurement.


## Half-size OTA tile, set A (16-17 Dec 2026)
Same method (`mm_netlist.py`, 193 gate offsets, tt 27 C 3.3 V, 4096 points, 0.4 V at 1.75 kHz, no resistor, Gear), seeds 1-8, on `tile_pex_pruned.spice` of the half-size tile.

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| SNDR (dB) | 55.55 | 57.06 | 55.56 | 57.45 | 52.90 | 57.19 | 58.75 | 56.91 |

Mean 56.42 dB, SD 1.76 dB, SE 0.62 dB, range 52.9 to 58.8. The unmismatched half-size tile gives 56.06 dB (10 GOhm) and 56.13 dB (no resistor, Gear). The loop's run-to-run spread is several dB, so a difference of this size to the unmismatched runs is not resolved. The PDK per-device set (B) was not run for the half-size tile; the sections above are the full-size tile.
