gds read tile_lab.gds
load tt_um_alexandercoabad_dsm2_adc
select top cell
extract do capacitance
extract do coupling
extract do local
extract all
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice subcircuit top on
ext2spice format ngspice
ext2spice -o tile_pex2.spice tt_um_alexandercoabad_dsm2_adc
quit -noprompt
