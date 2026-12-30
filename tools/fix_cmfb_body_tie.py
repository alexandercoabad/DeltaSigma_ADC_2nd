"""Restore the body (nwell) tie of the CMFB pfet sky130_fd_pr__pfet_g5v0d10v5_TRN9GB after finalize_tile.py removed its right guard-ring bar.
The parent cell (cmfb) lands li1+mcon on the right bar (local x 5.005..5.400 um, y 0.955..1.455 um) to tie the n-tap ring to the source net.
finalize_tile.py cut the ring li1 at x = 4.90 um, so that li1 no longer touches the ring (105 nm gap) and the nwell floated.
Fix: one li1 strap (x 4.85..5.10, y 0.955..3.595 um) from the end of the ring top bar to the parent li1. No tap/nsdm/nwell/hvi change.
usage: python3 -I fix_cmfb_body_tie.py in.gds out.gds"""
import klayout.db as db, sys
l=db.Layout(); l.read(sys.argv[1])
pc=l.cell('sky130_fd_pr__pfet_g5v0d10v5_TRN9GB')
li=l.find_layer(67,20)
pc.shapes(li).insert(db.Box(4850,955,5100,3595))
l.write(sys.argv[2]); print('strap added in',pc.name)
