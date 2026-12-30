# Precheck fix: nwell space to urpm (29 Dec 2026, second version)

Run 7: only `nwell_urpm` failed (nwell 0.1 um from the urpm of the 1 Mohm sense resistor, 0.7 um needed, 4 places, one per CMFB half).
Run 8 (my first fix: trim the pfet nwell by 0.6 um): nwell_urpm passed, but Magic DRC failed (nwell.1 width, diff/tap.17, diff/tap.19). Reason: the pfet `sky130_fd_pr__pfet_g5v0d10v5_TRN9GB` has an n-tap guard-ring bar on its right side, and the nwell edge there is the tap plus 0.33 um, so trimming the well alone cut the tap out of the well. My mistake: I had read the diffusion bounding box and missed the tap layer.

Fix now (tools/finalize_tile.py), in that one shared pfet cell only:
- the RIGHT guard-ring bar is removed (tap, nsdm, licon, li1, mcon of that bar); the left bar and the top and bottom bars stay (cut at x = 4.78 um), so the body contact remains and is the same net;
- nwell and hvi right edge trimmed to x = 5.125 um (tap edge 4.78 + 0.345, drain/source diffusion edge 4.725 + 0.4).

Checked here: nwell to urpm < 0.7 um: 0 (was 4). Magic drc(full) on the cmfb cell: same result as the unmodified cell that passed run 7 (only the usual single note in the resistor sub cell). Magic drc(full) on the whole tile, `drc listall why`: empty. KLayout sky130A_mr feol+beol+offgrid on the whole tile: 0 items.
NOT checked here: the real precheck (GitHub).

## Correction (30 Dec 2026): body tie restored

LVS (Magic extraction + netgen, cmfb cell vs `cmfb_half_sch_v3a`) showed that the version above left the nwell of the 4 CMFB core pfets FLOATING, contrary to the statement that "the body stays tied by the others". The ring bars are not the tie: the ring li1 has no contact to metal inside the pfet cell. The tie was made by the parent cell (cmfb), which lands li1+mcon on the right bar (local x 5.005..5.400 um, y 0.955..1.455 um). Cutting the ring li1 at x = 4.90 um left a 105 nm gap, so the ring (and the nwell) no longer reached the source net.

Fix (`tools/fix_cmfb_body_tie.py`, also in `tools/finalize_tile.py`): one li1 strap x 4.85..5.10, y 0.955..3.595 um in the same pfet cell, from the end of the ring top bar to the parent li1. No tap/nsdm/nwell/hvi change, so nwell-to-urpm is unchanged.

Checked: XOR against the previous GDS: only li1 (67/20), 4 strap places, 2.4 um2. KLayout sky130A_mr feol/beol/offgrid on the whole tile: 0. Magic drc(full) whole tile: no errors. LVS: cmfb vs schematic matches uniquely; whole tile (pfet flattened, decimator black-boxed) matches uniquely. Precheck: `gds` run #222 (commit af2b86d, 30 Dec) passes 19 of 19 with this fix; GDS md5 74860a7378b956b3feeb186af1cc5a11.
