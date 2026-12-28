load cap_side
select top cell
extract no all
extract do capacitance
extract do coupling
extract all
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice -o cap_side_para.spice cap_side
quit -noprompt
