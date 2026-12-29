# Top placement v2 (29 Dec 2026): real block sizes, NOT routed

`blocks/` holds the GDS of every block (copies of the repository cells). `place.py` (run `python3 -I place.py`) places the real GDS of every block in the 2x2 3v3 tile (319.24 x 225.76 um) and writes `top_placed.gds`, `placement.csv`, `placement.png`, `check_output.txt`.
39 blocks: macro CIC3+clkgen, 4 OTA, 2 cap_side, 20 TG, 4 CMFB halves, vcm MOS cap (2 pF), vcm replica, comparator, down shifter, 4 up shifters.
Sum of block boxes 47,763 um2 = 66.3 % of the die.

Checked: all blocks inside the die and left of x = 294 um (power stripes), no overlap, smallest gap between block boxes 2.01 um (check_output.txt). The top cell also holds the die outline (marker layer 235/4) and the three template power stripes on met4 (x 296-298, 302-304, 308-310, y 5-220.76) so the keep-out is visible.

Layout idea: p side on the left, n side on the right (OTAs and cap_side stacked, the 10 TGs of each side in a 2 x 5 column beside the OTAs); bottom 12 um channel for the ua[0..3] routes (x 78.7 to 136.6 on the bottom edge); macro top-left under the digital pins (9 um channel above it); CMFB, vcm cap, replica, comparator and up shifters in the right-hand region.

NOT done: no routing, no power straps, no pin routes, no tie-offs of unused outputs, no LVS/DRC of the top cell.
Known problems:
- cap_side still has met5 (8 shapes, 20 via4): the spec forbids met5. It has to be redrawn before the top can pass the precheck.
- Four up shifters are placed (p1a, p1, p2, cc); the complementary phases come from the out/outb pins, whose skew is not yet checked. The up shifter is far from the macro clock outputs (top-left); the routes will be about 100 um.
- CMFB halves sit above the capacitor row, 50 to 100 um from their OTAs; moving them next to the OTAs is a placement question for the router stage.
- The ua pins sit under the OTA/TG columns; their routes have to pass the 12 um channel and then go through the OTA row (met3/met4 over the OTAs is not checked).
- The CMFB box is the GDS bbox (28.66 wide); Magic reports 29.05, so the real gap between CMFB halves is about 1.6 um after that.
