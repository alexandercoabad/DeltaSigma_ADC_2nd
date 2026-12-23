#!/usr/bin/env bash
# Parasitic extraction of the 1x2 tile (analog part) and closed-loop SNDR on the extracted netlist.
# usage: bash layout/tile1x2/pex/run_pex.sh extract                    (a few seconds: tile_analog.gds, tile_pex.spice, sim/cap_report.txt)
#        bash layout/tile1x2/pex/run_pex.sh <corner>_<bin>[_a<amp>][_v<vref>] ...   (e.g. tt_9_h = hardened clock generator, tt_9_a0.199 = tone amplitude 0.199 V, tt_9_v0.401 = vref 0.401 V, tt_9_n = no extracted parasitic capacitors)   corner: tt ss ff sf fs t110 tm40; bin: coherent tone bin of the 4096-point FFT (7 or 9);  about 2 h per case
# needs: magic + sky130A from tools/setup_open_pdks.sh ($HOME/openeda), klayout, ngspice, python3-numpy, the sky130 model clone (make pdk)
set -u
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../.." && pwd)
export REPO=$ROOT DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp}
export PDK_ROOT=${PDK_ROOT:-$HOME/openeda/pdk/share/pdk} PDK=sky130A PATH=$HOME/openeda/magicinst/bin:$PATH
mkdir -p $SIMTMP $HERE/sim
extract() {
  cd $HERE && klayout -zz -r prep_tile.py > sim/prep.log 2>&1 && tail -3 sim/prep.log &&
  mkdir -p ext && (cd ext && magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc ../ext_pex_tile.tcl < /dev/null > ../sim/ext.log 2>&1) &&
  python3 clean_pex.py && python3 cap_report.py | tee sim/cap_report.txt
}
declare -A CR=([tt]="tt 27 1.8" [ss]="ss 125 1.62" [ff]="ff -40 1.98" [sf]="sf 27 1.8" [fs]="fs 27 1.8" [t110]="tt 110 1.8" [tm40]="tt -40 1.8")
for c in "$@"; do
  if [ $c = extract ]; then extract || exit 1; continue; fi
  [ -f $HERE/tile_pex.spice ] || extract || exit 1
  # case = <corner>_<bin>[_a<amplitude V>][_v<vref V>], e.g. tt_9 or tt_9_a0.199 or tt_9_v0.401
  IFS=_ read -r k m x1 x2 x3 <<< "$c"; unset CLK; cr=(${CR[$k]}); amp=0.2; vref=0.4; tag=""
  pexf=$HERE/tile_pex.spice
  for x in $x1 $x2 $x3; do case $x in
    h) tag=${tag}_h; export CLK=hard;;                                    # h = clock generator as hardened in layout/dec_clk (hardened_clk.py) a*) amp=${x#a}; tag=${tag}_$x;; v*) vref=${x#v}; tag=${tag}_$x;;
    n) tag=${tag}_n; grep -v '^C' $HERE/tile_pex.spice > $HERE/sim/tile_pex_nocap.spice; pexf=$HERE/sim/tile_pex_nocap.spice;; esac; done   # n = same netlist without the 303 extracted parasitic capacitors (MIM capacitors, devices and the clock generator stay)
  export PEX=$pexf
  f=$HERE/sim/pex_${k}_M$m$tag.json; [ -f $f ] && continue
  (cd $ROOT/dsm1/sim; python3 $HERE/run_sndr_pex.py ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=$vref vin_amp=$amp && echo default > ${f%.json}_solver.txt) ||
  (cd $ROOT/dsm1/sim; echo "gear (the default solver aborted)" > ${f%.json}_solver.txt; SOLVEROPT='method=gear' python3 $HERE/run_sndr_pex.py ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=$vref vin_amp=$amp) || echo "FAILED $c"
  [ -f $f ] && python3 -c "import json;r=json.load(open('$f'));print('%s: SNDR %.1f dB  SFDR %.1f dB  vcm %.3f V'%('$c',r['SNDR_dB'],r['SFDR_dB'],r['vcm']))"
done
