proc mk {tag fet args} {
    cellname create top_$tag
    load top_$tag
    eval magic::gencell sky130::$fet inst_$tag $args
    save top_$tag
    set child [lindex [cellname list children top_$tag] 0]
    if {$child eq ""} { select top cell; set child [lindex [cellname list children top_$tag] 0] }
    load $child
    save $child
    puts "PCELL $tag $child"
}
# warm-up: the first generator call in a fresh Magic has no box tool yet, so its device cell comes out empty
# device family and finger geometry come from the environment (design/params.py exports them, see build.sh); defaults = the 3.3 V half-size OTA
proc env {k d} { if {[info exists ::env($k)]} { return $::env($k) } else { return $d } }
set DEV [env OTA_DEV g5v0d10v5]
mk warm sky130_fd_pr__nfet_$DEV w 4.0 l 2.0 nf 1 guard 1
mk mp sky130_fd_pr__pfet_$DEV w [env MP_W 4.0] l [env MP_L 2.0] nf [env MP_NF 16] conn_gates 1 guard 1
mk mn sky130_fd_pr__nfet_$DEV w [env MN_W 4.0] l [env MN_L 2.0] nf [env MN_NF 4] conn_gates 1 guard 1
mk hp sky130_fd_pr__pfet_$DEV w [env HP_W 5.0] l [env HP_L 0.5] nf [env HP_NF 30] conn_gates 1 guard 1
mk hn sky130_fd_pr__nfet_$DEV w [env HN_W 5.0] l [env HN_L 0.5] nf [env HN_NF 10] conn_gates 1 guard 1
quit -noprompt
