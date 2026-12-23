#!/usr/bin/env bash
# One variant of the cap search: tile_pex.spice with a group of the 303 extracted capacitors removed (rm) or kept alone (only), closed-loop SNDR at one tone.
# usage: bash layout/tile1x2/pex/capsearch_run.sh <rm|only> <group> <bin> [amplitude V, default 0.2] [corner, default tt]
#   groups: see 'python3 layout/tile1x2/pex/capsearch.py list' (net_g, pair_g_out, blk_comp18_0, clock, supply, big10, rank_1of_8, net_g.h1, ...). about 2 h per run; result sim/cs_<mode>-<group>_M<bin>[_a<amp>][_<corner>].json (+ _bits.npy, _cap.json)
set -u
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/../../.." && pwd)
export REPO=$ROOT DEVSET=1v8 SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp}
mode=$1; grp=$2; m=$3; amp=${4:-0.2}; k=${5:-tt}
declare -A CR=([tt]="tt 27 1.8" [ss]="ss 125 1.62" [ff]="ff -40 1.98" [sf]="sf 27 1.8" [fs]="fs 27 1.8" [t110]="tt 110 1.8" [tm40]="tt -40 1.8"); cr=(${CR[$k]})
mkdir -p $SIMTMP $HERE/sim; tag=cs_${mode}-${grp}_M$m; [ "$amp" != 0.2 ] && tag=${tag}_a$amp; [ $k != tt ] && tag=${tag}_$k
export PEX=$HERE/sim/$tag.spice; f=$HERE/sim/$tag.json
python3 $HERE/capsearch.py make $mode $grp $PEX > $HERE/sim/${tag}_cap.json || exit 1; cat $HERE/sim/${tag}_cap.json
(cd $ROOT/dsm1/sim; python3 $HERE/run_sndr_pex.py ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=0.4 vin_amp=$amp && echo default > ${f%.json}_solver.txt) ||
(cd $ROOT/dsm1/sim; echo "gear (the default solver aborted)" > ${f%.json}_solver.txt; SOLVEROPT='method=gear' python3 $HERE/run_sndr_pex.py ${cr[0]} ${cr[1]} ${cr[2]} 4096 $f M=$m vref=0.4 vin_amp=$amp) || echo "FAILED $tag"
rm -f $PEX; [ -f $f ] && python3 -c "import json;r=json.load(open('$f'));print('$tag: SNDR %.1f dB  SFDR %.1f dB'%(r['SNDR_dB'],r['SFDR_dB']))"
