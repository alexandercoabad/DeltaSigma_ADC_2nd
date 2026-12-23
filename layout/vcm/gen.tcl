# vcm replica = the OTA core at 1/4 width (sizes from design/params.json via the environment, see build.sh), as multifinger PDK cells
proc env {k d} { if {[info exists ::env($k)]} { return $::env($k) } else { return $d } }
proc mk {tag args} {
    cellname create top_$tag; load top_$tag; box 0 0 0 0
    eval magic::gencell sky130::$args
    save top_$tag
    set child [lindex [cellname list children top_$tag] 0]
    if {$child ne ""} { load $child; save $child }
    puts "PCELL $tag $child"
}
set DEV [env OTA_DEV g5v0d10v5]
# warm-up: the first generator call in a fresh Magic has no box tool yet, so its device cell comes out empty
mk warm sky130_fd_pr__nfet_$DEV inst_warm w 4.0 l 2.0 nf 1 guard 1
mk mp sky130_fd_pr__pfet_$DEV inst_mp w [env MP_W 3.2] l [env MP_L 2.0] nf [env MP_NF 5] conn_gates 1 guard 1
mk mn sky130_fd_pr__nfet_$DEV inst_mn w [env MN_W 4.0] l [env MN_L 2.0] nf [env MN_NF 1] conn_gates 1 guard 1
mk hp sky130_fd_pr__pfet_$DEV inst_hp w [env HP_W 3.75] l [env HP_L 0.5] nf [env HP_NF 10] conn_gates 1 guard 1
mk hn sky130_fd_pr__nfet_$DEV inst_hn w [env HN_W 3.125] l [env HN_L 0.5] nf [env HN_NF 4] conn_gates 1 guard 1
quit -noprompt
