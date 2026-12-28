export HOME=/home/claude PDK_ROOT=/home/claude/pdkbuild/share/pdk SKY130PR=/home/claude/entry/pdk/skywater-pdk-libs-sky130_fd_pr PATH=/home/claude/magicinst/bin:$PATH SOLVEROPT="method=gear" LEAK=1e10
cd "$(dirname "$0")"
for b in 5 9 11 13 6 10 8 7; do for kd in rcs rcs0; do
  [ -f results/wr_${kd}_bin$b.json ] && continue
  echo "$kd $b start $(date +%T)" >> q.log
  KIND=$kd BIN=$b python3 batch.py > out_${kd}_$b.txt 2>&1
  [ -f results/wr_${kd}_bin$b.json ] && echo "$kd $b ok $(tail -1 out_${kd}_$b.txt | grep -o 'sndr_dB[^,]*')" >> q.log || echo "$kd $b FAILED" >> q.log
done; done
echo ALLDONE >> q.log
