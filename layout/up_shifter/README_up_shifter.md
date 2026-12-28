# lvl_up: 1.8 V to 3.3 V up level shifter (28 Dec 2026)

Closes the "seven up shifters do not exist" item of `layout1/README_layout1.md`. One cell, one input, **both** outputs (`out` = in, `outb` = not in), all devices `g5v0d10v5`.

Circuit (`lvl_up_sch.spice`): input inverter on the 1.8 V rail (nfet 2/0.5, pfet 4/0.5) gives `inb`; nfets N1 4/0.5 (gate in, drain outb) and N2 4/0.5 (gate inb, drain out) pull down; cross-coupled pfets P1, P2 1/0.5 to the 3.3 V rail restore. Only the nfet gates see 0..1.8 V; every other oxide sees at most the 3.3 V rail (device limit 5.5 V). Pins: in out outb vddl vddh gnd.

## Checks (all in my sandbox)
| check | result |
|---|---|
| Magic `drc(full)` | 0 |
| KLayout `sky130A_mr.drc` FEOL, BEOL, offgrid | 0 items |
| Netgen LVS vs `lvl_up_sch.spice` | match uniquely, pins equivalent |
| LVS fault injections (must fail): P1 gate to the wrong net, N1 width 4 to 2, input pfet on the 3.3 V rail | all three detected |
| size | 29.215 x 16.770 um = 490 um2 (bounding box) |

## Transient simulation of the schematic (ngspice, `sim_up.py`, 5 V thick-oxide models, 50 fF on each output, 1 ns input edges)
Supplies are varied independently (vddl is the 1.8 V rail, vddh the 3.3 V rail):
| process / T | vddl / vddh | tPLH | tPHL | out high / low |
|---|---|---|---|---|
| ss, -40 C | 1.62 / 2.97 | 1.95 ns | 1.20 ns | 2.97 / 0.000 V |
| ss, 125 C | 1.62 / 2.97 | 2.18 | 1.17 | 2.97 / 0 |
| tt, 27 C | 1.80 / 3.30 | 1.46 | 0.84 | 3.30 / 0 |
| ff, -40 C | 1.98 / 3.63 | 1.12 | 0.70 | 3.63 / 0 |
| ff, 125 C | 1.98 / 3.63 | 1.29 | 0.70 | 3.63 / 0 |
| ss, -40 C | 1.62 / 3.63 | 1.98 | 1.40 | 3.63 / 0 |
| ff, -40 C | 1.62 / 3.63 | 1.39 | 0.97 | 3.63 / 0 |
| ss, -40 C | 1.98 / 2.97 | 1.39 | 0.84 | 2.97 / 0 |
The delay is under 2.2 ns against a 250 ns clock period. Narrower nfets did not hold up: with N1/N2 = 2 um the ss, -40 C, 1.62 V / 3.63 V case slows to 9 ns, and with 1 um it fails at that corner (no switching in 2 us at 1.62 V / 2.97 V). 4/1 is the size drawn.

## Not checked
- Post-layout (extracted RC) simulation of the cell; the `_ext.spice` has no parasitics (cthresh/rthresh infinite).
- Mismatch and Monte Carlo: the pfet/nfet ratio is the weak point (1 um pfets against 4 um nfets); the margin at the corners above is wide but not quantified for mismatch.
- Edge-rate dependence: the input edges were 1 ns; the clock generator's real edges (up to about 100 ns skew paths) were not used.
- Latch-up and well tap spacing are not part of Magic or KLayout DRC; each device has its own guard ring.
- The cell has not been placed or routed in the tile.

## How many are needed
The clock generator gives complementary pairs (p1a/p1ab, p1/p1b, p2/p2b) and cc. One `lvl_up` gives a pair through `out` and `outb`, so **4 cells, not 7**: about 1,960 um2 (7 cells would be 3,430 um2). The skew between `out` and `outb` (inverter delay of the input stage plus the latch) is not zero: the time between p1a and p1ab edges has to be checked against the non-overlap time of the clock phases in the loop simulation before relying on that. If it matters, drive the pair from the clock generator's own phase and use only `out`.

## Re-run
`bash build.sh` (needs magic and `PDK_ROOT`; builds lvl_up.mag, DRC, extraction, GDS), then `bash lvs.sh`. Simulation: `SKY130PR=<path to skywater-pdk-libs-sky130_fd_pr> python3 sim_up.py 4 1` (needs the `simlib` of the second-order repo's `sim/common`).
## Area note
490 um2 is 2.4 times the 208 um2 down shifter. Devices are in one row with 3 um and 2.7 um gaps for the different-voltage wells (nwell.8) and three routing channels; a tighter placement could save a good part of it but I have not tried.
