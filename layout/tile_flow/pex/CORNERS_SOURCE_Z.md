# Source impedance and extra corners on the tile (1-2 Dec 2026)

> **Full-size tile numbers.** This file describes the earlier full-size-OTA tile (Dec 2026). The half-size tile figures are in the top-level README and ; numbers below were not regenerated.
Netlist `tile_pex_pruned.spice` (wiring C, junction areas), 4096 samples, 0.4 V at 1.75 kHz, 16-bin band, 10 GOhm out-g path. Baseline: tt 27 C 3.3 V, ideal source, 56.39 dB.
`RSRC` in `tb_top_sndr_RSRC.py` puts a series resistor between each of the three sources (vin, vrp, vrn) and the tile pins.

| Test | SNDR | Solver | bit density |
|---|---|---|---|
| tt, 1 kOhm source impedance | 55.73 dB | Gear (default stopped at 129 us) | 0.4973 |
| tt, 10 kOhm source impedance | 61.09 dB | Gear (default stopped early) | 0.4961 |
| sf, 27 C, 3.3 V | 50.08 dB | default | 0.4998 |
| fs, 27 C, 3.3 V | 51.73 dB | default | 0.4971 |
| tt, 110 C, 3.3 V | 47.77 dB | default | 0.4963 |

Reading (single runs, no noise or mismatch; the ideal first-order loop alone spans 52-66 dB, SD 2.7 dB, from the start state):
* Source impedance: 1 and 10 kOhm are inside the run-to-run spread on both sides of the baseline (55.7, 61.1 vs 56.4); no degradation seen. The RC settling (10 kOhm x 2 pF = 20 ns of a 488 ns half period) is small, as expected. Matched Gear baseline at ideal sources (1 mOhm), added 2 Dec: 59.00 dB, density 0.4976 (`top_sndr_pexp_tt_gearbase_r1e10.json`), so the 1 and 10 kOhm runs are -3.3 and +2.1 dB from it, inside the spread.
* sf, fs: 4.5-6 dB below tt, like ss (51.7 dB); not a resolved effect on its own.
* 110 C: 47.8 dB, below the ideal-loop range and the lowest value of all tile runs; consistent with leakage/threshold offset growing with temperature, but matched control without junction areas, 2 Dec (Gear, the default solver stalled): 46.53 dB (`top_sndr_pexn_tt_t110n_gear_r1e10.json`). Both netlists are 9-12 dB below tt at 27 C, so the 110 C degradation is real in this model; the cause (leakage, threshold shift) was not isolated.
