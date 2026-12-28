gds read tile_mod.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
flatten tile_flat
load tile_flat
select top cell
extract do resistance
extract do capacitance
extract do coupling
extract unique
extract all
ext2sim labels on
ext2sim -o tile_flat.sim tile_flat
extresist tolerance 10
extresist all
ext2spice lvs off
ext2spice hierarchy off
ext2spice cthresh 0
ext2spice rthresh 0
ext2spice extresist on
ext2spice format ngspice
ext2spice -o tile_rc.spice tile_flat
quit -noprompt
