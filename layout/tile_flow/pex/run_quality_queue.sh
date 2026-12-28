export HOME=/home/claude PDK_ROOT=/home/claude/pdkbuild/share/pdk SKY130PR=/home/claude/entry/pdk/skywater-pdk-libs-sky130_fd_pr PATH=/home/claude/magicinst/bin:$PATH SOLVEROPT="method=gear"
cd "$(dirname "$0")"
for c in psrr lvl_m20 lvl_m3 lvl_m40 idle_dc; do echo "$c start $(date +%T)" >> queue.log; python3 tb_tile_quality.py $c > results/$c.out 2>&1; echo "$c end $(date +%T)" >> queue.log; done
