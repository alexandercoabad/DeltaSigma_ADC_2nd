# Transmission gate of small devices (1.8 V design: nfet 0.5/0.15, pfet 1.5/0.15, one finger each, sky130 01v8): scripted layout, DRC, extraction.  Run via build_small.sh.
# The wiring of make_tg_mf.tcl (0.5 um via pads) does not fit a 0.5 um wide device whose source/drain strips are only 0.22 um apart, so this script wires with small pads:
# a 0.26 um m2contact (via1 + metal1 + metal2 pad) on the strip's own metal1 (0.23 x 0.5 um), vertical metal2 stubs up (net a, left strips) and down (net b, right strips), one metal2 bar each.
# Parameters from the environment: NAME (cell), WN, WP (um), L (um), GAP (um between the device outlines), DEV (01v8), DEFECT (openstrip: leave the pfet 'a' strip unwired; LVS must fail).
proc env_or {n d} { global env; if {[info exists env($n)]} { return $env($n) } else { return $d } }
set NAME [env_or NAME tg_1v8]; set WN [env_or WN 0.5]; set WP [env_or WP 1.5]; set L [env_or L 0.15]; set GAP [env_or GAP 0.5]; set DEV [env_or DEV 01v8]; set DEFECT [env_or DEFECT none]
proc rect {x1 y1 x2 y2} { box [format %.3fum $x1] [format %.3fum $y1] [format %.3fum $x2] [format %.3fum $y2] }
proc bbox_um {inst} { select cell $inst; set v [box values]
  return [list [expr {[lindex $v 0]*0.005}] [expr {[lindex $v 1]*0.005}] [expr {[lindex $v 2]*0.005}] [expr {[lindex $v 3]*0.005}]] }
load $NAME -quiet
rect 0 0 0 0
magic::gencell sky130::sky130_fd_pr__nfet_$DEV mn w $WN l $L nf 1 guard 1 conn_gates 1
lassign [bbox_um mn] nx1 ny1 nx2 ny2
set xn [expr {($nx1+$nx2)/2.0}]; set yn [expr {($ny1+$ny2)/2.0}]
rect [expr {$nx2+$GAP}] $ny1 [expr {$nx2+$GAP}] $ny1
magic::gencell sky130::sky130_fd_pr__pfet_$DEV mp w $WP l $L nf 1 guard 1 conn_gates 1
lassign [bbox_um mp] px1 py1 px2 py2
set xp [expr {($px1+$px2)/2.0}]; set yp [expr {($py1+$py2)/2.0}]
set dy [expr {$yn-$yp}]
if {$dy > 0.001} { select cell mp; move north [format %.3fum $dy] } elseif {$dy < -0.001} { select cell mp; move south [format %.3fum [expr {-$dy}]] }
set yp $yn
puts [format "ORIGINS nfet (%.3f,%.3f) pfet (%.3f,%.3f)" $xn $yn $xp $yp]
set sx [expr {($L+0.29)/2.0}]                  ;# strip centre offset from the device centre (contacted pitch = L + 0.29 um)
set yc $yn; set ya [expr {$yc+0.55}]; set yb [expr {$yc-0.55}]
proc pad {x y} { rect [expr {$x-0.13}] [expr {$y-0.13}] [expr {$x+0.13}] [expr {$y+0.13}]; paint m2contact
                 rect [expr {$x-0.13}] [expr {$y-0.17}] [expr {$x+0.13}] [expr {$y+0.17}]; paint metal1
                 rect [expr {$x-0.13}] [expr {$y-0.17}] [expr {$x+0.13}] [expr {$y+0.17}]; paint metal2 }          ;# met2.5: 0.085 um metal2 enclosure of the via on one pair of sides
proc stub {x y1 y2} { rect [expr {$x-0.07}] [expr {min($y1,$y2)}] [expr {$x+0.07}] [expr {max($y1,$y2)}]; paint metal2 }
set an [expr {$xn-$sx}]; set bn [expr {$xn+$sx}]; set ap [expr {$xp-$sx}]; set bp [expr {$xp+$sx}]
pad $an $yc; pad $bn $yc; pad $bp $yc; stub $an $yc $ya; stub $bn $yc $yb; stub $bp $yc $yb
if {$DEFECT ne "openstrip"} { pad $ap $yc; stub $ap $yc $ya }
rect [expr {$an-0.07}] [expr {$ya-0.1}] [expr {$ap+0.07}] [expr {$ya+0.1}]; paint metal2        ;# net a: both drains
rect [expr {$bn-0.07}] [expr {$yb-0.1}] [expr {$bp+0.07}] [expr {$yb+0.1}]; paint metal2        ;# net b: both sources
# patches so that the labels sit on real layers of this cell (they overlap the children's paint)
set gyn [expr {$yn+0.61}]; set gyp [expr {$yp+1.155}]       ;# top gate bar (metal1, 0.03 um bar above the poly contact pads)
rect [expr {$xn-0.1}] [expr {$gyn-0.03}] [expr {$xn+0.1}] [expr {$gyn+0.03}]; paint metal1
rect [expr {$xp-0.1}] [expr {$gyp-0.03}] [expr {$xp+0.1}] [expr {$gyp+0.03}]; paint metal1
set rn [expr {$xn+0.79}]; set rp [expr {$xp+0.79}]                                                 ;# right side of the guard rings (li centre line)
rect [expr {$rn-0.085}] [expr {$yn-0.2}] [expr {$rn+0.085}] [expr {$yn+0.2}]; paint locali
rect [expr {$rp-0.085}] [expr {$yp-0.2}] [expr {$rp+0.085}] [expr {$yp+0.2}]; paint locali
proc pin {name x y layer} { rect $x $y $x $y; label $name c $layer }
pin a $an $ya metal2
pin b $bp $yb metal2
pin en $xn $gyn metal1
pin enb $xp $gyp metal1
pin vss $rn $yn locali
pin vdd $rp $yp locali
foreach n {a b en enb vss vdd} { findlabel $n; port make }
puts "built"
save $NAME
drc euclidean on
drc style drc(full)
select top cell
drc check
drc catchup
puts "DRC_RULES_VIOLATED: [expr {[llength [drc listall why]]/2}]"
puts "DRC_COUNT: [drc listall count]"
foreach {r b} [drc listall why] { puts "RULE: $r" }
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
