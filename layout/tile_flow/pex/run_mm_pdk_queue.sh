#!/bin/bash
# Whole-loop mismatch Monte Carlo with the PDK per-device model (see mm_pdk_netlist.py). Seeds 101..108, one ngspice job at a time, no resistor, Gear solver, tt 27 C 3.3 V; about 80 min each.
# usage: SKY130PR=<original clone> MM_PR=<patched copy, built by analog/mismatch.py> bash run_mm_pdk_queue.sh [seeds...]; finished seeds are skipped.
cd "$(dirname "$0")"; SEEDS=${@:-101 102 103 104 105 106 107 108}; D=${MM_DIR:-/tmp/mmpdk}; mkdir -p $D results; ORIG=$SKY130PR
for s in $SEEDS; do
  [ -f results/top_sndr_pexp_tt_mmpdk$s.json ] && continue
  SKY130PR=$ORIG python3 mm_pdk_netlist.py $s $D/mm$s.spice | tee -a results/mmpdk_netlists.log
  SKY130PR=$MM_PR NETLIST=$D/mm$s.spice SOLVEROPT="method=gear" TAG=_mmpdk$s python3 tb_top_sndr.py pexp tt 27 3.3 4096 >> results/mmpdk_run.log 2>&1
done
