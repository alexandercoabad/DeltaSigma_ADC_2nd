gds read tile_bb.gds
load tt_um_alexandercoabad_dsm2_adc
select top cell
extract no all
extract do local
extract do resistance
extract all
ext2spice lvs
ext2spice cthresh infinite
ext2spice subcircuit top on
ext2spice -o tile_ext.spice tt_um_alexandercoabad_dsm2_adc
quit -noprompt
