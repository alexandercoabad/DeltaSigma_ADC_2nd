# Flat extraction of the tile for LVS (lvs_tile.sh).  No ports: the pins are labels, lvs_tile.sh adds the header.
gds read tile.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
extract unique
extract all
ext2spice lvs
ext2spice hierarchy off
ext2spice -o tile_ext.spice tt_um_alexandercoabad_dsm_adc
quit -noprompt
