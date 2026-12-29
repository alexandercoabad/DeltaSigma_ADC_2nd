# vcm MOS capacitor, sky130A thick oxide nfet_g5v0d10v5: gate = vcm, source, drain and bulk = gnd.   Parametric: W, L (um), NF fingers per row, NR rows.
#   cap ~ NR*NF*W*L*Cox.   Env: W L NF NR GAPR NAME.   Pins: vcm gnd.
proc env_or {n d} { global env; if {[info exists env($n)]} { return $env($n) } else { return $d } }
set NAME [env_or NAME moscap]; set W [env_or W 20]; set L [env_or L 2]; set NF [env_or NF 16]; set NR [env_or NR 1]; set GAPR [env_or GAPR 0.6]
proc rect {x1 y1 x2 y2} { box [format %.3fum $x1] [format %.3fum $y1] [format %.3fum $x2] [format %.3fum $y2] }
proc bbox_um {inst} { select cell $inst; set v [box values]
  return [list [expr {[lindex $v 0]*0.005}] [expr {[lindex $v 1]*0.005}] [expr {[lindex $v 2]*0.005}] [expr {[lindex $v 3]*0.005}]] }
proc paintr {layer x1 y1 x2 y2} { rect $x1 $y1 $x2 $y2; paint $layer }
proc sn {v} { return [expr {round($v*100)/100.0}] }
proc v12 {x y} { set x [sn $x]; set y [sn $y]; paintr metal1 [expr {$x-0.25}] [expr {$y-0.25}] [expr {$x+0.25}] [expr {$y+0.25}]; paintr m2contact [expr {$x-0.13}] [expr {$y-0.13}] [expr {$x+0.13}] [expr {$y+0.13}]
                 paintr metal2 [expr {$x-0.25}] [expr {$y-0.25}] [expr {$x+0.25}] [expr {$y+0.25}] }
proc v01 {x y} { set x [sn $x]; set y [sn $y]; paintr locali [expr {$x-0.25}] [expr {$y-0.25}] [expr {$x+0.25}] [expr {$y+0.25}]; paintr viali [expr {$x-0.085}] [expr {$y-0.085}] [expr {$x+0.085}] [expr {$y+0.085}]
                 paintr metal1 [expr {$x-0.25}] [expr {$y-0.25}] [expr {$x+0.25}] [expr {$y+0.25}] }
load $NAME -quiet
set PITCH [expr {$L+0.29}]
set y0 0.0; set rows {}
for {set r 0} {$r < $NR} {incr r} {
  rect 0 $y0 0 $y0
  magic::gencell sky130::sky130_fd_pr__nfet_g5v0d10v5 m$r w $W l $L nf $NF guard 1 conn_gates 1
  lassign [bbox_um m$r] bx1 by1 bx2 by2
  select cell m$r; move north [format %.3fum [expr {$y0-$by1}]]
  lassign [bbox_um m$r] bx1 by1 bx2 by2
  set xc [expr {($bx1+$bx2)/2.0}]; set yc [expr {($by1+$by2)/2.0}]
  # strips at xc + (i - NF/2)*PITCH, i = 0..NF   (source/drain strips; all go to gnd)
  for {set i 0} {$i <= $NF} {incr i} {
    set x [expr {$xc+($i-$NF/2.0)*$PITCH}]; v12 $x $yc
  }
  set xa [expr {$xc-$NF/2.0*$PITCH}]; set xb [expr {$xc+$NF/2.0*$PITCH}]
  paintr metal2 [expr {$xa-0.25}] [expr {$yc-0.25}] [expr {$xb+0.25}] [expr {$yc+0.25}]
  # ring to gnd: left and right edge of the guard ring, mid height
  set rl [expr {$bx1+0.325}]; set rr [expr {$bx2-0.325}]
  foreach rx [list $rl $rr] { v01 $rx $yc; v12 $rx $yc }
  paintr metal2 [expr {$rl-0.25}] [expr {$yc-0.25}] [expr {$rr+0.25}] [expr {$yc+0.25}]
  # gate: pad on the top gate bar (centre of the cell), m2 jog to the right bus beyond the ring
  set gy [expr {$yc+$W/2.0+0.32}]
  paintr metal1 [expr {$xc-0.25}] $gy [expr {$xc+0.25}] [expr {$gy+0.5}]; v12 $xc [expr {$gy+0.25}]
  paintr metal2 [expr {$xc-0.15}] [expr {$gy+0.25-0.15}] [expr {$bx2+1.0+0.15}] [expr {$gy+0.25+0.15}]
  # gnd bar to the left bus
  paintr metal2 [expr {$bx1-1.0-0.15}] [expr {$yc-0.25}] [expr {$rl+0.25}] [expr {$yc+0.25}]
  lappend rows [list $bx1 $by1 $bx2 $by2 $yc $gy]
  puts [format "ROW %d bbox %.3f %.3f %.3f %.3f yc %.3f" $r $bx1 $by1 $bx2 $by2 $yc]
  set y0 [expr {$by2+$GAPR}]
}
set bxL [expr {[lindex [lindex $rows 0] 0]-1.0}]; set bxR [expr {[lindex [lindex $rows 0] 2]+1.0}]
set yLo [expr {[lindex [lindex $rows 0] 4]-0.25}]; set yHi [expr {[lindex [lindex $rows end] 5]+0.4}]
paintr metal2 [expr {$bxL-0.15}] $yLo [expr {$bxL+0.15}] [expr {[lindex [lindex $rows end] 4]+0.25}]
paintr metal2 [expr {$bxR-0.15}] [expr {[lindex [lindex $rows 0] 5]+0.1}] [expr {$bxR+0.15}] $yHi
rect $bxL $yLo $bxL $yLo; label gnd c metal2
rect $bxR $yHi $bxR $yHi; label vcm c metal2
foreach n {gnd vcm} { findlabel $n; port make }
puts "built"
save $NAME
drc euclidean on; drc style drc(full); select top cell; drc check; drc catchup
puts "DRC_COUNT: [drc listall count]"
puts [drc listall why]
select top cell; set v [box values]
puts [format "SIZE_UM: %.3f x %.3f" [expr {([lindex $v 2]-[lindex $v 0])*0.005}] [expr {([lindex $v 3]-[lindex $v 1])*0.005}]]
extract all; ext2spice lvs; ext2spice cthresh infinite; ext2spice rthresh infinite; ext2spice -o ${NAME}_ext.spice
gds write ${NAME}.gds
puts "EXTRACTED"
quit -noprompt
