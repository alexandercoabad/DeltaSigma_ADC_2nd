# Tile modulator parasitic extraction and bias check (28 Nov 2026)

> **Full-size tile numbers.** This file describes the earlier full-size-OTA tile (Dec 2026). The half-size tile figures are in the top-level README and ; numbers below were not regenerated.
1. `tile_mod.gds` = `../tile.gds` with the instances `tt_um_cic2_decimator` and both `levelshift` removed (klayout: `t.erase(inst)`), so only the modulator and its routing in the tile remain.
2. `pex.tcl` (Magic, flat, C + coupling, no R) -> `tile_pex.spice`; `ca.tcl` extracts `cap_array` alone -> `ca_pex.spice` (plate-overlap capacitance already inside the MIM devices).
3. `make_tile_pex.py`: node renames (VAPWR->vdda, VGND->gnd, ua[0..5]->vin,vrp,vrn,vcm,clk,out; q, qb, g, t, b from the Magic `use` positions of the six TGs), removes 297 fF plate overlap, lumps 417 couplings < 1 fF -> `tile_pex_pruned.spice` (subckt `dsm_top_pex`, 269 devices, 1843 fF total C, no wire R).
4. `tb_psr_loop.py` (the earlier testbench; needs `pex/dsm_top_pex_pruned.spice` = this netlist and `common/simlib.py`).

## Results (tb_psr_loop, no bias element, power-up Vdda 0->3.3 V in 2 us, clock from 4 us, tt 27 C, 24 clocks per level, last 8 clocks of each... 16 counted bits per level)
| g at t = 0 | density at vin = 0 / +0.3 / -0.4 V (ideal 0.50 / 0.69 / 0.25) | out swing | g range |
|---|---|---|---|
| 0 V | 0.50 / 0.75 / 0.25 | 1.12-2.13 V | 1.51-1.75 V |
| 3.3 V | 0.50 / 0.625 / 0.25 | 1.12-2.12 V | 1.51-1.75 V |
Both start states end in the same g range as the earlier-floorplan extraction (1.51-1.75 V). The +0.3 V density is 12/16 and 10/16 bits: one counting step (0.0625) either side of the ideal 0.69, so it shows no bias or offset problem but is not a precision figure (SNDR not run on the tile).
Limits: wiring C only, no wire R, no junction-leak model beyond the PDK, typical corner only; the decimator and level shifters are not in this netlist (the extracted level shifters were added in a separate run, `gate_loads/`: 59.51 dB, all bits identical; the decimator's own gate load is still not modelled); total C 1843 fF vs 1599 fF for the earlier-floorplan extraction.

## Closed-loop DC check on the tile netlist (tb_top_loop.py, no bias element, 32 clocks per level, first 16 skipped, 16 counted bits)
| corner | vcm | density at vin = 0 / +0.3 / -0.4 V (ideal 0.50 / 0.688 / 0.25) | out swing |
|---|---|---|---|
| tt, 27 C, 3.3 V | 1.631 V | 0.500 / 0.688 / 0.250 | 1.11-2.11 V |
| ss, 125 C, 3.0 V | 1.512 V | 0.500 / 0.688 / 0.250 | 0.95-2.00 V |
| ff, -40 C, 3.6 V | 1.767 V | 0.500 / 0.688 / 0.250 | 1.12-2.25 V |
(`loop_tile_*.json`.)  SNDR on the tile netlist: running (first attempt without a bias element and default solver options stopped at 80 us in ngspice).
