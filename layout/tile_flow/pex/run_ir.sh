#!/bin/sh
cd "$(dirname "$0")"
export SKY130PR=${SKY130PR:?set SKY130PR}
export DROP_P=0.065 RISE_G=0.026
LEAK=1e10 TAG=_ir_r1e10 python3 tb_top_sndr_RSRC.py pexp tt 27 3.3 4096 > ir_tt.log 2>&1
if [ ! -f results/top_sndr_pexp_tt_ir_r1e10.json ]; then
  echo "default failed, retry gear" >> ir_tt.log
  LEAK=1e10 SOLVEROPT="method=gear" TAG=_ir_gear_r1e10 python3 tb_top_sndr_RSRC.py pexp tt 27 3.3 4096 > ir_tt_gear.log 2>&1
fi
echo DONE > ir.done
