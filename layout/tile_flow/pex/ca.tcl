gds read tile_mod.gds
load cap_array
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
ext2spice -o ca_pex.spice cap_array
quit -noprompt
