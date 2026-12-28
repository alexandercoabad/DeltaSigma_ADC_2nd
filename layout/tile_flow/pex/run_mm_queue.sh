#!/bin/bash
# Whole-loop mismatch Monte Carlo on the extracted tile (assumed mismatch, see mm_netlist.py): seeds 1..8, one ngspice job at a time, no resistor, Gear solver, tt 27 C 3.3 V.
# usage: SKY130PR=... bash run_mm_queue.sh [seeds...]   ; finished seeds (results/top_sndr_pexp_tt_mm<seed>.json) are skipped. About 70 min per seed.
cd "$(dirname "$0")"; SEEDS=${@:-1 2 3 4 5 6 7 8}; D=${MM_DIR:-/tmp/mm}; mkdir -p $D results
for s in $SEEDS; do
  [ -f results/top_sndr_pexp_tt_mm$s.json ] && continue
  python3 mm_netlist.py $s $D/mm$s.spice | tee -a results/mm_netlists.log
  NETLIST=$D/mm$s.spice SOLVEROPT="method=gear" TAG=_mm$s python3 tb_top_sndr.py pexp tt 27 3.3 4096 >> results/mm_run.log 2>&1
done
