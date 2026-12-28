# layout2: blocks reused from the first-order 3.3 V tile (28 Dec 2026)

Copied unchanged from the first-order repo (DeltaSigma_ADC, `layout/blocks`, `layout/<cell>`, `layout/tile2x2`), except the decimator, which is the new 1x1 macro (GDS run #157, commit in `decimator_commit_id.json`). Sizes from the GDS bounding boxes.

| block | file | size (um) | instances in the 2nd-order tile | pins |
|---|---|---|---|---|
| OTA, OTA_SCALE 0.5 (header 150/0.5, pfet 64/2, nfet 16/2, footer 50/0.5) | `blocks/ota_core.gds` | 50.93 x 41.11 | 4 | vdda gnd g out en enb |
| vcm replica (1/4 of the OTA) | `blocks/vcm_replica.gds` | 25.74 x 37.19 | 1 | vcm vdda gnd en enb |
| comparator (StrongARM + NOR latch) | `blocks/comp_compact.gds` | 69.91 x 38.63 | 1 | inp inn clk q qb vdda gnd |
| level shifter, DOWN 3.3 V to 1.8 V | `blocks/levelshift.gds` | 12.29 x 16.93 | 1 (comparator output to the decimator) | in out vddl gnd |
| CIC3 decimator + 1.8 V clock generator, 1x1 macro | `blocks/tt_um_cic3_decimator.{gds,lef,v}` | 161.00 x 111.52 | 1 | TT digital pins; uio_out[2..7] and uio_oe[7] carry p1a p1ab p1 p1b p2 p2b cc |
Schematics and extracted netlists of the four analog blocks are in `schematics/` (the `*_sch.spice` are the LVS references; the `*_ext.spice` are Magic extractions). `tile_flow/` is the first-order tile assembly flow to adapt (`topdef.py` = blocks, floorplan and nets as data; `top_geom.py` = placement and overlap check; `top_route.py` = router; `check_tile.sh` = DRC/LVS of the tile; `pex/`, `pex_rc/` = extraction notes). `def/` holds the 2x2 3.3 V template (die 319.24 x 225.76 um, 51 pins).

## Not reusable (drawn new in layout1 or still open)
switch 8/24 (layout1), set E capacitor arrays and vcm capacitor (layout1), up level shifters, CMFB inverter and sense resistor (open). The 1.8 V cells of the second-order repo (`ota80`, `vcm80`, `tg16`, `latch`, `mim50`) use 01v8 devices and are not included.

## Caveats
- The comparator is a different StrongARM from the latch in `sim/dsm2_fd.py` (real_latch); the loop must be re-simulated with this comparator as laid out.
- The OTA is the 0.5-scale core (634 uA at ss/-40 2.97 V, 1.88 mW per loop in the simulations); the 0.25 version (389 uA) has no layout.
- These cells were DRC and LVS clean in the first-order repo; I have not re-run those checks here on the copies.
