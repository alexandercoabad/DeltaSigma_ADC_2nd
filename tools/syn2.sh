#!/bin/bash
# usage: MODE=yosys|rca|fa syn2.sh name files...
N=$1; shift; MODE=${MODE:-yosys}
case $MODE in
 yosys) PRE="synth -flatten -top tt_um_cic3_decimator -run :fine"; POST="synth -top tt_um_cic3_decimator -run fine:check";;
 rca) PRE="proc; flatten; opt_expr; opt_clean; wreduce; peepopt; opt_clean
techmap -map rca_map.v
synth -top tt_um_cic3_decimator -run coarse:fine"; POST="synth -top tt_um_cic3_decimator -run fine:check";;
 fa) PRE="synth -flatten -top tt_um_cic3_decimator -run :fine"; POST="synth -top tt_um_cic3_decimator -run fine:check
extract_fa -fa
techmap -map fa_map.v
opt_clean";;
esac
cat > w/syn_$N.ys <<EOF
read_liberty -overwrite -setattr liberty_cell -lib sky.lib
read_verilog -sv $@
hierarchy -check -top tt_um_cic3_decimator
$PRE
$POST
dfflibmap -liberty sky.lib
abc -script AREA_0.abc -liberty sky.lib
opt_clean -purge
tee -o w/stat_$N.txt stat -liberty sky.lib
write_verilog -noattr w/nl_$N.v
EOF
yowasp-yosys -q -l w/log_$N.txt w/syn_$N.ys >/dev/null 2>&1
grep -E "Chip area" w/stat_$N.txt | tail -1; grep -E "fa_1|dfxtp_2|xor2_2|xnor2_2" w/stat_$N.txt | head -4
