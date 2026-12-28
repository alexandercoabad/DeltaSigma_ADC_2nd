#!/bin/bash
# One extra half-size-tile test per call, for .github/workflows/extra-tests.yml (about 40-70 min each on a GitHub runner).
# usage: bash layout/tile2x2/pex/extra_test.sh <case>      cases: sf fs t110 rs1k rs10k pexn_tt pexn_ss pexn_ff  rc_<rcs|rcs0|rcsn>_<bin>
#        tone_<bin> start_<n> vdd30 vdd36 tm40 t85 amp_2 amp_6 mmpdk_<101..108>
#        third batch (19 Dec 2026): pexn_t110 vdd30g sstone_<pexp|pexn>_<bin> tile_gl pinres
# Results land in layout/tile2x2/pex/results/ and layout/tile2x2/pex_rc/results/ (uploaded as an artifact by the workflow).
set -u
ROOT=$(cd "$(dirname "$0")/../../.." && pwd); PEX=$ROOT/layout/tile2x2/pex; RC=$ROOT/layout/tile2x2/pex_rc
export SKY130PR=${SKY130PR:-$ROOT/pdk/skywater-pdk-libs-sky130_fd_pr} SIMTMP=${SIMTMP:-$ROOT/.simtmp} LEAK=1e10
export PDK_ROOT=$HOME/openeda/pdk/share/pdk PATH=$HOME/openeda/magicinst/bin:$PATH
export PEX
mkdir -p $SIMTMP $PEX/results $RC/results; c=$1
exec > >(tee $PEX/results/log_$c.txt) 2>&1          # keep a log in the artifact so a failed job can be diagnosed
run_pex() {   # script kind corner temp tag ; default solver first, Gear if no result file
  sc=$1; k=$2; co=$3; t=$4; tag=$5; v=${6:-3.3}; f=$PEX/results/top_sndr_${k}_${co}${tag}.json
  rm -f $f $PEX/results/top_sndr_${k}_${co}${tag}_gear.json      # a stale file of the same name would hide a failed run
  [ -n "${GEARONLY:-}" ] || (cd $PEX; TAG=$tag python3 $sc $k $co $t $v 4096)
  [ -f $f ] || (cd $PEX; TAG=${tag}_gear SOLVEROPT='method=gear' python3 $sc $k $co $t $v 4096)
}
case $c in
  sf)   run_pex tb_top_sndr.py pexp sf 27 _r1e10 ;;
  fs)   run_pex tb_top_sndr.py pexp fs 27 _r1e10 ;;
  t110) run_pex tb_top_sndr.py pexp tt 110 _r1e10_110C ;;
  rs1k|rs10k)
    python3 - <<'P'
import os
s = open(os.environ['PEX'] + '/tb_top_sndr.py').read()
s = s.replace("Bvin vin 0", "Bvin vin_s 0").replace("Bvrp vrp 0", "Bvrp vrp_s 0").replace("Bvrn vrn 0", "Bvrn vrn_s 0")
r = 'Rsv vin_s vin {os.environ.get("RSRC","1m")}\\nRsp vrp_s vrp {os.environ.get("RSRC","1m")}\\nRsn vrn_s vrn {os.environ.get("RSRC","1m")}\\nXd vdda 0 clk vin'
assert 'Xd vdda 0 clk vin' in s
open(os.path.join(os.environ['PEX'], 'tb_top_sndr_RS.py'), 'w').write(s.replace('Xd vdda 0 clk vin', r))
P
    if [ $c = rs1k ]; then export RSRC=1k; else export RSRC=10k; fi
    run_pex tb_top_sndr_RS.py pexp tt 27 _$c ;;
  pexn_tt) GEARONLY=1 run_pex tb_top_sndr.py pexn tt 27 _v2_r1e10 ;;
  pexn_ss) run_pex tb_top_sndr.py pexn ss 125 _r1e10 ;;
  pexn_ff) run_pex tb_top_sndr.py pexn ff -40 _r1e10 ;;
  rc_*)
    IFS=_ read -r _ kd bin <<< "$c"
    W=$RC/build; mkdir -p $W; cd $W
    # 1. tile without decimator and level shifters (KLayout), 2. Magic extresist, 3. RC netlists
    klayout -b -r $PEX/make_tile_mod.py -rd src=$ROOT/gds/tt_um_alexandercoabad_dsm_adc.gds -rd dst=$W/tile_mod.gds
    cp $PEX/ca_pex.spice $RC/rc.tcl $RC/make_tile_rc.py .
    magic -dnull -noconsole -T sky130A -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc rc.tcl < /dev/null
    # the half-size OTA's wide PMOS diffusion net is called ota_core_0.hp.D0 (D30 in the full-size layout): lump it like the supplies
    sed -i "s/'ota_core_0.hp.D30', 'vcm_replica_0.hp.D0'}/'ota_core_0.hp.D30', 'ota_core_0.hp.D0', 'vcm_replica_0.hp.D0'}/" make_tile_rc.py
    python3 make_tile_rc.py
    python3 - <<'P'
import re
s = open('tile_rcs_pruned.spice').read()
open('tile_rcsn_pruned.spice', 'w').write(re.sub(r' (ad|as|pd|ps)=[^ \n]+', '', s))      # no junction areas
z = []
for l in s.split('\n'):
    t = l.split()
    if l.startswith('R') and len(t) == 4: l = ' '.join(t[:3] + ['1m'])                    # resistors shorted
    z.append(l)
open('tile_rcs0_pruned.spice', 'w').write('\n'.join(z))
P
    cp tile_rcs_pruned.spice tile_rcsn_pruned.spice tile_rcs0_pruned.spice $RC/
    cd $RC
    python3 - <<'P'
import os
s = open('tb_top_sndr.py').read()
s = s.replace('sys.path.insert(0, "/home/claude/cc/dsm_adc/common")', "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'common'))")
s = s.replace("sys.path.insert(0, '/home/claude/cc/dsm_adc/common')", 'pass')
s = s.replace("'rcsn': 'tile_rcsn_pruned.spice'}", "'rcsn': 'tile_rcsn_pruned.spice', 'rcs0': 'tile_rcs0_pruned.spice'}")
open('tb_top_sndr_ci.py', 'w').write(s)
P
    SOLVEROPT='method=gear' python3 - <<P
import sys, os, json
sys.argv = ['x']; import tb_top_sndr_ci as tb
r, bits = tb.run('$kd', 'tt', 27, 3.3, 4096, fin_bin=$bin); r['fin_bin'] = $bin
json.dump(r, open('results/wr_${kd}_bin${bin}.json', 'w')); open('results/bits_${kd}_bin${bin}.txt', 'w').write(''.join('1' if b else '0' for b in bits)); print(json.dumps(r))
P
    ;;
  # ---- more tests ----
  tone_*)  FIN_BIN=${c#tone_} run_pex tb_top_sndr.py pexp tt 27 _r1e10_bin${c#tone_} ;;       # SNDR at another coherent tone, ideal wires
  start_*) START=${c#start_} run_pex tb_top_sndr.py pexp tt 27 _r1e10_start${c#start_} ;;     # same netlist, different start-up transient: the loop's own run-to-run spread
  vdd30)   run_pex tb_top_sndr.py pexp tt 27 _r1e10_v30 3.0 ;;
  vdd30l)  RELTOL=1e-3 GEARONLY=1 run_pex tb_top_sndr.py pexp tt 27 _r1e10_v30_rt3 3.0 ;;     # looser tolerance retry of the 3.0 V case
  vdd36)   run_pex tb_top_sndr.py pexp tt 27 _r1e10_v36 3.6 ;;
  tm40)    run_pex tb_top_sndr.py pexp tt -40 _r1e10_tm40 ;;
  t85)     run_pex tb_top_sndr.py pexp tt 85 _r1e10_t85 ;;
  amp_*)   AMP=0.${c#amp_} run_pex tb_top_sndr.py pexp tt 27 _r1e10_amp${c#amp_} ;;           # amp_2 = 0.2 V, amp_6 = 0.6 V (-12 / -2.5 dBFS)
  noload)  unset LEAK; GEARONLY=1 run_pex tb_top_sndr.py pexp tt 27 _noload ;;                   # control for gateload: same runner, Gear, no resistor, no shifters
  gateload)                                                                                    # level shifters on q and clk (5 fF / 30 fF), no resistor, Gear: bits vs the unloaded no-resistor run
    unset LEAK; (cd $PEX && python3 make_gate_loads.py)
    NETLIST=$PEX/gate_loads/tile_pex_with_shifters_half.spice GEARONLY=1 run_pex tb_top_sndr.py pexp tt 27 _loads
    python3 - <<PY
a=open("$PEX/results/top_bits_pexp_tt_noleak_gear.txt").read().strip(); b=open("$PEX/results/top_bits_pexp_tt_loads_gear.txt").read().strip()
n=min(len(a),len(b)); d=sum(x!=y for x,y in zip(a,b))
open("$PEX/results/gateload_compare.txt","w").write(f"bits compared {n}, differing {d}, lengths {len(a)} {len(b)}\n"); print(open("$PEX/results/gateload_compare.txt").read())
PY
    ;;
  pre_ideal) (cd $ROOT/dsm1/sim && python3 run_sndr.py tt 27 3.3 4096 ../results/half_ideal_allTGx0p5.json M=5 tg_scale=0.5) ;;     # pre-layout, modulator alone, half-size OTA (common/amp_core.py default), ideal clock and comparator
  pre_real)  (cd $ROOT/dsm1/sim && python3 run_sndr.py tt 27 3.3 4096 ../results/half_realclk_realcomp_allTGx0p5.json M=5 real_clk=1 real_comp=1 pts_per_cycle=200 reltol=1e-4 vntol=1e-7 tg_scale=0.5) ;;   # about 35 min
  pre_real_gear|pre_real_gear_t3|pre_real_gear_rt3)     # pre_real aborted at cycle 1661 of 4354 with the default solver: retry with Gear (t3: trtol=3; rt3: reltol 1e-3)
    case $c in pre_real_gear) SO='method=gear'; RT=1e-4;; pre_real_gear_t3) SO='method=gear trtol=3'; RT=1e-4;; *) SO='method=gear'; RT=1e-3;; esac
    (cd $ROOT/dsm1/sim && SOLVEROPT="$SO" python3 run_sndr.py tt 27 3.3 4096 ../results/half_${c}.json M=5 real_clk=1 real_comp=1 pts_per_cycle=200 reltol=$RT vntol=1e-7 tg_scale=0.5) ;;
  mmpdk_*|mmpdkl_*)                                                                                     # PDK per-device mismatch, seeds 101..108, no resistor, Gear
    seed=${c#mmpdk*_}; unset LEAK; RT=''; case $c in mmpdkl_*) export RELTOL=1e-3; RT=_rt3;; esac; export MM_PR=$ROOT/.mmpr; ORIG=$SKY130PR
    [ -d $MM_PR ] || (cd $ROOT/analog && SKY130PR=$ORIG MM_PR=$MM_PR python3 mismatch.py)
    cd $PEX; mkdir -p $SIMTMP/mm
    SKY130PR=$ORIG python3 mm_pdk_netlist.py $seed $SIMTMP/mm/mm$seed.spice
    SKY130PR=$MM_PR NETLIST=$SIMTMP/mm/mm$seed.spice SOLVEROPT='method=gear' TAG=_mmpdk$seed$RT timeout 330m python3 tb_top_sndr.py pexp tt 27 3.3 4096 ;;
  # ---- third batch: what the full-size tile has and the half-size tile still lacked ----
  pexn_t110) run_pex tb_top_sndr.py pexn tt 110 _r1e10_110C ;;                                    # 110 C without junction areas (full-size: 46.53 dB, Gear)
  vdd30g)    GEARONLY=1 run_pex tb_top_sndr.py pexp tt 27 _r1e10_v30_gear 3.0 ;;                   # 3.0 V at the default reltol 1e-4 (the default solver did not finish; _v30_rt3 used 1e-3)
  sstone_*)  IFS=_ read -r _ kd bin <<< "$c"                                                       # ss 125 C / 3.0 V at another tone, with (pexp) and without (pexn) junction areas: paired statistic
             FIN_BIN=$bin run_pex tb_top_sndr.py $kd ss 125 _r1e10_ss_bin$bin ;;
  tile_gl)                                                                                         # gate-level replay of the half-size tile bitstream through the hardened decimator
    sudo apt-get install -y iverilog
    [ -d $ROOT/.sc_hd ] || git clone --depth 1 https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd $ROOT/.sc_hd
    SC_HD_CELLS=$ROOT/.sc_hd/cells bash $ROOT/layout/tile2x2/gl/run_gl.sh ;;                       # uses ../pex/results/top_bits_pexp_tt_noleak_gear.txt (half-size, 56.1 dB); writes gl/result.txt and gl_code.txt
  pinres)                                                                                          # pin-to-terminal and stripe-to-block resistance of the half-size layout (OTA and vcm were redrawn)
    pip install --break-system-packages klayout scipy numpy || pip install klayout scipy numpy
    W=$RC/build; mkdir -p $W; cd $W
    klayout -b -r $PEX/make_tile_mod.py -rd src=$ROOT/gds/tt_um_alexandercoabad_dsm_adc.gds -rd dst=$W/tile_mod.gds
    cp $RC/rc.tcl .
    magic -dnull -noconsole -T sky130A -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc rc.tcl < /dev/null 2>&1 | tail -5 || true
    ls tile_flat.res.ext
    python3 -I $RC/pin_res.py tile_flat.res.ext | tee $RC/results/pinres_half_pins.txt
    python3 -I $RC/net_res.py | tee $RC/results/net_res_tile_half.txt                                # worst driver-to-load path per net (writes net_res.json here)
    sed 's/487e-6/243e-6/' $RC/supply_ir.py > $RC/supply_ir_half.py                                # OTA current of the half-size OTA (243 uA at TT)
    python3 $RC/supply_ir_half.py | tee $RC/results/pinres_half_supply.txt ;;
  *) echo "unknown case $c"; exit 2 ;;
esac
