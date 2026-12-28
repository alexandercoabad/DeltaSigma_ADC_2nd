"""manual patch after fix_slits_tile.py: one Z-shaped jog (pad above, wire below, overlap only 45 nm in x) at about (180.4, 87.9) um on met3 left a diagonal width of 0.15 um.
The box widens the pad to the wire's right edge, so the neck is 0.36 um wide.  Same net as both pieces (the pad and the wire are one polygon after fix_slits_tile.py)."""
import pya, os
ly = pya.Layout(); ly.read(os.environ['GDS']); top = ly.top_cell(); li = ly.find_layer(70, 20)
top.shapes(li).insert(pya.Box(180440, 88010, 180755, 88310))
ly.write(os.environ['GDS']); print('patched')
