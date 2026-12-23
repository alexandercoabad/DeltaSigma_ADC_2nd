#!/bin/bash
run(){ python3 tb_sc.py $1 $2 $3 > "r_$1_$2_$3.json" 2>&1; }
run tt 27 1.8; run ss 125 1.62
run ff -40 1.98; run ss 125 1.8
run ff -40 1.8; run sf 27 1.8
run fs 27 1.8; run ss -40 1.62
run ff 125 1.98
touch done.flag
