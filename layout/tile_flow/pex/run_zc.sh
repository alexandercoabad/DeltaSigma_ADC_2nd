#!/bin/sh
cd "$(dirname "$0")"
export SKY130PR=/tmp/claude-0/-home-claude/318a3e76-7672-5f8b-ba26-845f3f4acbe9/scratchpad/wip/entry/pdk/skywater-pdk-libs-sky130_fd_pr LEAK=1e10
one() { # name kind corner temp rs
  n=$1; shift
  RSRC=$4 TAG=_${n}_r1e10 python3 tb_top_sndr.py $1 $2 $3 3.3 4096 > zc_$n.log 2>&1
  if [ ! -f results/top_sndr_$1_$2_${n}_r1e10.json ]; then
    echo "default solver failed, retry gear" >> zc_$n.log
    RSRC=$4 SOLVEROPT="method=gear" TAG=_${n}_gear_r1e10 python3 tb_top_sndr.py $1 $2 $3 3.3 4096 > zc_${n}_gear.log 2>&1
  fi
}
one rs1k pexp tt 27 1k
one sf pexp sf 27 1m
one fs pexp fs 27 1m
one t110 pexp tt 110 1m
one rs10k pexp tt 27 10k
echo DONE > zc.done
