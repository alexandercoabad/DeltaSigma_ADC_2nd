# 3.3 V tile: top placement v2 (29 Dec 2026), real block sizes, not routed

Files: `layout/top/` (`place.py`, `blocks/` = GDS copies of every block, `top_placed.gds`, `placement.csv`, `placement.png`, `check_output.txt`, `README_top_placement.md`). Run `python3 -I layout/top/place.py` to regenerate. Replaces the estimated positions of `layout/floorplan/floorplan.csv` (v1, old block sizes), which are not valid.

## What it is
The real GDS of 39 blocks placed in the 2x2 3.3 V tile (319.24 x 225.76 um, 72,100 um2): macro CIC3 + clock generator (161 x 111.52 um), 4 OTA (50.93 x 41.1), 2 cap_side, 20 TG (tg_x1_mf), 4 CMFB halves (28.66 x 28.685, `V33_LAYOUT_CMFB_v3.md`), the 2 pF vcm MOS capacitor (30.05 x 30.59, `V33_LAYOUT_VCMCAP.md`), vcm replica, comparator, down shifter, 4 up shifters (`lvl_up`, 29.2 x 16.8). The top cell also holds the die outline (marker 235/4) and the three template power stripes on met4 (x 296-298, 302-304, 308-310, y 5 to 220.76).
Arrangement: p side left, n side right (each cap_side directly above its OTA pair, the ten TGs of each side in a 2 x 5 column beside the OTAs); a 12 um channel at the bottom for the routes from ua[0..3] (x 78.7 to 136.6 um); the macro top-left under the digital pins (9 um channel above it); CMFB, vcm capacitor, replica, comparator and up shifters in the right-hand region.

## Checks (`check_output.txt`; I re-computed them from `top_placed.gds` with KLayout)
- 39 blocks, sum of boxes 47,763 um2 = 66.3 % of the die; no overlaps; smallest gap between block boxes 2.01 um (TG to TG); all blocks inside the die and left of the stripes (right-most block ends at x = 289.7 um, stripes start at 294); lowest block at y = 12 um.
- These are bounding-box checks. Not run: DRC or LVS of the top cell, routing, power straps, pin routes, tie-offs of unused outputs.

## Known problems (as stated in `README_top_placement.md`, plus my reading)
- `cap_side` still has met5 (8 shapes, 20 via4 each, 16 met5 shapes in the top GDS): the Tiny Tapeout analog specification forbids met5; redraw before the precheck.
- CMFB halves: a row at x 170 to 290, y 108 to 137 um, above the capacitor row; the P-side OTAs are at x 2 to 108, i.e. about 150 to 250 um away (the README says 50 to 100). Each CMFB couples the P and N OTA outputs through the shared cm node, so a position nearer the middle (the 36 um gap between the sides now holds only TG columns) or beside the OTAs is a placement question for the router stage. The real gap between CMFB halves is about 1.6 um (box 28.66 wide, Magic reports 29.05).
- Up shifters (four: p1a, p1, p2, cc; the complementary phases come from out/outb, whose skew against the phase non-overlap is not yet checked) are about 80 to 100 um from the macro's clock outputs; the routes pass the comparator and vcm region and must stay away from the comparator inputs.
- The ua pins sit under the OTA/TG columns; their routes pass the 12 um channel and then the OTA row (met3/met4 over the OTAs is not checked).
- Free space: above the up shifters and right of the comparator; room to move the CMFB row.

## Next
Redraw cap_side without met5; decide the CMFB position; route (power straps first, then ua pins, summing nodes and clock phases); then DRC, LVS and a parasitic-extracted loop run.
