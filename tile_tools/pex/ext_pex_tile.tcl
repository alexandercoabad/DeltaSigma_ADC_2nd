# parasitic (capacitance to substrate + coupling) extraction of the analog part of the 1x2 tile; run in pex/ext (run_pex.sh does)
gds read ../tile_analog.gds
load tt_um_alexandercoabad_dsm_adc
select top cell
extract no all
extract do local
extract do capacitance
extract do coupling
extract all
ext2spice lvs off
ext2spice hierarchy off
ext2spice cthresh 0.05
ext2spice format ngspice
ext2spice -o ../tile_pex_raw.spice tt_um_alexandercoabad_dsm_adc
quit -noprompt
