proc mk {tag args} {
    cellname create top_$tag
    load top_$tag
    box 0 0 0 0
    eval magic::gencell sky130::sky130_fd_pr__cap_mim_m3_1 inst_$tag $args
    save top_$tag
    set child [lindex [cellname list children top_$tag] 0]
    if {$child ne ""} { load $child; save $child }
    puts "PCELL $tag $child"
}
mk warm w 5.0 l 5.0
mk u785 w 7.85 l 7.85
quit -noprompt
