#!/usr/bin/env bash
# Copy the checked 1.8 V cells into layout/blocks18 (what the tile router reads); the cap array loses its met5 stripes (cap_nomet5.py).
cd "$(dirname "$0")/.."; mkdir -p blocks18
cp ota/ota_core.gds ota/ota_core_sch.spice comp18/comp18.gds comp18/comp_sch.spice \
   vcm/vcm_replica.gds vcm/vcm_replica_sch.spice tg_mf/tg_1v8.gds tg_mf/tg_1v8_sch.spice mim/cap_array_sch.spice dec_clk/tt_um_cic2_decimator_crop.gds dec_clk/dec_clk_crop_ref.spice blocks18/
python3 tile1v8/cap_nomet5.py mim/cap_array.gds blocks18/cap_array.gds
