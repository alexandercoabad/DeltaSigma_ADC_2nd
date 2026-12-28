# lvl_up: 1.8 V -> 3.3 V up level shifter, scripted layout (thick-oxide g5v0d10v5).  Run via build.sh.
proc rect {x1 y1 x2 y2} { box [format %.3fum $x1] [format %.3fum $y1] [format %.3fum $x2] [format %.3fum $y2] }
proc bbox_um {inst} { select cell $inst; set v [box values]
  return [list [expr {[lindex $v 0]*0.005}] [expr {[lindex $v 1]*0.005}] [expr {[lindex $v 2]*0.005}] [expr {[lindex $v 3]*0.005}]] }
proc via2 {x y} { rect [expr {$x-0.25}] [expr {$y-0.25}] [expr {$x+0.25}] [expr {$y+0.25}]; paint metal1
                  rect [expr {$x-0.13}] [expr {$y-0.13}] [expr {$x+0.13}] [expr {$y+0.13}]; paint m2contact }
proc via3 {x y} { rect [expr {$x-0.15}] [expr {$y-0.15}] [expr {$x+0.15}] [expr {$y+0.15}]; paint m3contact }
proc m2v {x ya yb} { rect [expr {$x-0.15}] [expr {min($ya,$yb)-0.2}] [expr {$x+0.15}] [expr {max($ya,$yb)+0.2}]; paint metal2 }
proc m1v {x ya yb} { rect [expr {$x-0.15}] [expr {min($ya,$yb)-0.15}] [expr {$x+0.15}] [expr {max($ya,$yb)+0.15}]; paint metal1 }
proc m3h {xa xb y} { rect [expr {min($xa,$xb)-0.2}] [expr {$y-0.2}] [expr {max($xa,$xb)+0.2}] [expr {$y+0.2}]; paint metal3 }
proc pin {name x y layer} { rect $x $y $x $y; label $name c $layer }
set NAME lvl_up
load $NAME -quiet
set PITCH 0.79; set L 0.5
# name type W strip0-net strip1-net gate-net ring-net gap-before
set DEVS {
 {pi p 4.0 vddl inb  in   vddl 0.0}
 {ni n 2.0 gnd  inb  in   gnd  3.0}
 {n1 n 4.0 gnd  outb in   gnd  1.0}
 {n2 n 4.0 gnd  out  inb  gnd  1.0}
 {p1 p 1.0 vddh outb out  vddh 3.0}
 {p2 p 1.0 vddh out  outb vddh 2.7}
}
set x 0.0
array set XC {}; array set HY {}; array set RN {}
foreach d $DEVS {
  lassign $d nm t w s0 s1 g ring gap
  set x [expr {$x+$gap}]
  rect $x 0 $x 0
  magic::gencell sky130::sky130_fd_pr__[expr {$t eq "n" ? "nfet" : "pfet"}]_g5v0d10v5 $nm w $w l $L nf 1 guard 1 conn_gates 1
  lassign [bbox_um $nm] bx1 by1 bx2 by2
  set xc [expr {($bx1+$bx2)/2.0}]; set yc [expr {($by1+$by2)/2.0}]
  select cell $nm; move north [format %.3fum [expr {-$yc}]]
  set XC($nm) $xc; set HY($nm) [expr {($by2-$by1)/2.0}]
  set RN($nm) [expr {$t eq "n" ? $bx2-0.325 : $bx2-0.475}]
  puts [format "DEV %s xc %.3f hy %.3f right %.3f" $nm $xc $HY($nm) $bx2]
  set x [expr {$bx2+0.0}]
  set xmax $bx2
}
# per-device pin vias (strip0 at xc-PITCH/2, strip1 at xc+PITCH/2 ; gate via on the top bar)
set top 0.0; set bot 0.0
foreach d $DEVS { lassign $d nm t w; set hy [expr {$w/2.0}]
  if {$HY($nm) > $top} {set top $HY($nm)}; set bot [expr {-$top}] }
# tracks (m3 horizontal): above: gate nets; below: supplies and drain nets
set y0 [expr {$top+1.5}]
array set TOPY [list in $y0 inb [expr {$y0+0.8}] out [expr {$y0+1.6}] outb [expr {$y0+2.4}]]
array set BOTY [list vddh [expr {-$y0}] vddl [expr {-$y0-0.8}] gnd [expr {-$y0-1.6}] outb [expr {-$y0-2.4}] inb [expr {-$y0-3.2}] out [expr {-$y0-4.0}]]
array set GUT [list inb [expr {$xmax+1.0}] out [expr {$xmax+1.8}] outb [expr {$xmax+2.6}]]
array set TLO {}; array set THI {}
proc extend {arr net x} { upvar $arr A; if {![info exists A($net)]} {set A($net) [list $x $x]} else { lassign $A($net) a b; set A($net) [list [expr {min($a,$x)}] [expr {max($b,$x)}]] } }
array set TX {}; array set BX {}
foreach d $DEVS {
  lassign $d nm t w s0 s1 g ring gap
  set xc $XC($nm)
  foreach {net xs} [list $s0 [expr {$xc-$PITCH/2}] $s1 [expr {$xc+$PITCH/2}]] {
    via2 $xs 0; m2v $xs 0 $BOTY($net); via3 $xs $BOTY($net); extend BX $net $xs }
  set gy [expr {$w/2.0+0.32}]
  rect [expr {$xc-0.25}] $gy [expr {$xc+0.25}] [expr {$gy+0.5}]; paint metal1; via2 $xc [expr {$gy+0.25}]; m2v $xc [expr {$gy+0.25}] $TOPY($g); via3 $xc $TOPY($g); extend TX $g $xc
  # ring to supply: m1 strap from the ring right edge down to the supply track
  set rn $RN($nm); set ry 0.0
  rect [expr {$rn-0.115}] [expr {$ry-0.2}] [expr {$rn+0.115}] [expr {$ry+0.2}]; paint locali
  rect [expr {$rn-0.115}] [expr {$ry-0.115}] [expr {$rn+0.115}] [expr {$ry+0.115}]; paint viali
  rect [expr {$rn-0.2}] [expr {$ry-0.2}] [expr {$rn+0.2}] [expr {$ry+0.2}]; paint metal1
  m1v $rn $ry [expr {$BOTY($ring)}]
  via2 $rn $BOTY($ring); m2v $rn $BOTY($ring) $BOTY($ring); via3 $rn $BOTY($ring); extend BX $ring $rn
}
# horizontal tracks
foreach n [array names TX] { lassign $TX($n) a b; if {[info exists GUT($n)]} {set b $GUT($n)}; m3h $a $b $TOPY($n) }
foreach n [array names BX] { lassign $BX($n) a b; if {[info exists GUT($n)]} {set b $GUT($n)}; m3h $a $b $BOTY($n) }
# gutter wraps for nets that have both gate (top) and drain (bottom) pins
foreach n {inb out outb} { set gx $GUT($n); m2v $gx $TOPY($n) $BOTY($n); via3 $gx $TOPY($n); via3 $gx $BOTY($n) }
# ports: in (top track, left end), out/outb (top tracks, gutter end), supplies bottom tracks
lassign $TX(in) a b
pin in  $a $TOPY(in) metal3
pin out  $GUT(out) $TOPY(out) metal3
pin outb $GUT(outb) $TOPY(outb) metal3
foreach n {vddh vddl gnd} { lassign $BX($n) a b; pin $n $a $BOTY($n) metal3 }
foreach n {in out outb vddh vddl gnd} { findlabel $n; port make }
puts "built"
save $NAME
drc euclidean on
drc style drc(full)
select top cell
drc check
drc catchup
puts "DRC_RULES_VIOLATED: [expr {[llength [drc listall why]]/2}]"
puts [drc listall why]
select top cell
set v [box values]
puts [format "SIZE_UM: %.3f x %.3f" [expr {([lindex $v 2]-[lindex $v 0])*0.005}] [expr {([lindex $v 3]-[lindex $v 1])*0.005}]]
extract all
ext2spice lvs
ext2spice cthresh infinite
ext2spice rthresh infinite
ext2spice -o ${NAME}_ext.spice
gds write ${NAME}.gds
puts "EXTRACTED"
quit -noprompt
