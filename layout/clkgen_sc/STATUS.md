# Standard-cell clock generator: layout status

**Layout done and checked** (`lay_sc.py`, run by `check.sh`; the checks need magic, klayout and netgen-lvs like the other cells).
Two abutting rows of sky130_fd_sc_hd cells with a wiring channel between them (same scheme as comp18 / clkgen18: mcon + met1 pad + via1 + met2 stub to a met3 track, tracks packed left-edge).
The ring (cross-coupled NOR core, early and late chains) is folded over both rows, the 48-cell comparator-clock chain is the right part. 86 logic cells + 32 tap cells, 16 tracks.

| item | result |
|---|---|
| size | 181.6 x 17.6 um (about 3,200 um2; the custom clkgen18 is 189 x 55 um) |
| Magic DRC (flat) | clean |
| KLayout official sky130A deck | 0 items |
| LVS (Netgen, extracted vs `clkgen_sc_ref.spice` + `sclib.spice`) | Circuits match uniquely (610 devices, 308 nets) |
| negative tests | phase short, cut chain, wrong driver size, one via removed from the layout: all detected |

Ports (met3, label at x = -2.2 um on the left edge): clk p1a p1ab p1 p1b p2 p2b cc vdda gnd.
Tile integration: done (`layout/tile1v8/topdef.py` uses `clkgen_sc`; tile check PASS, 6115 devices, 8 of 8 negatives). Not done: no wire resistance in the extraction (capacitance only, no coupling); the clock lines were not extracted in the tile, so the longer routes to the switches are not in the timing table; no loop SNDR with this clock generator.

**Post-layout edge timing** (`lay/tb_pex.py`, extracted capacitance to substrate, 3 clock cycles, same bench as `tb_sc.py`): `lay/sim/pex_timing_table.txt`. Wiring lengthens the delays by about 30 %, all dead times stay positive (smallest 2.6 ns at ff).
The old hardening files (`harden/`) are not needed any more for this macro.
