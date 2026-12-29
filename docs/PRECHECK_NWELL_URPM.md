# Precheck fix: nwell space to urpm (29 Dec 2026)

Precheck result of the first run: everything passed (Magic DRC, LEF read, KLayout FEOL/BEOL/offgrid, pin, boundary, power pin, layer, cell name, hvtp, lvtn, special_cl, analog pin) except `nwell_urpm`: nwell must be 0.7 um from urpm.

Cause: in each of the 4 CMFB half cells the right nwell edge of the pfet `sky130_fd_pr__pfet_g5v0d10v5_TRN9GB` is 0.1 um from the urpm marker of the 1 Mohm sense resistor (nwell right edge x=188.48, urpm left edge x=188.58 um in the first one; same at 219.5, 250.5, 281.5). The precheck reports it once because the pfet is one shared cell.
Fix (in `tools/finalize_tile.py`): the right nwell edge of that pfet cell is trimmed by 0.6 um (nwell now ends 0.4 um beyond the p+ diffusion on that side). Nothing else changed.

Checked here: nwell-to-urpm separation < 0.7 um: 4 violations before, 0 after (my own KLayout check on the final GDS); KLayout sky130A_mr FEOL on the new GDS: 0 items. NOT checked here: the full TT precheck (it runs on GitHub), whether the trimmed well changes the pfet's behaviour (it is a well edge 0.4 um from the diffusion, far from the channel; no extraction was run).
