gds read tile_mod.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
extract unique
extract do capacitance
extract do coupling
extract all
ext2spice lvs off
ext2spice hierarchy off
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice format ngspice
ext2spice -o tile_pex.spice tt_um_alexandercoabad_dsm_adc
quit -noprompt
