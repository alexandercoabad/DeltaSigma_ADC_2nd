# flat DRC: the PDK device cells are checked inside the top cell (alone, their unconnected gate pads break metal1 minimum area)
load comp18
flatten comp18_flat
load comp18_flat
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
puts "DRC_COUNT: [drc listall count]"
set why [drc listall why]
foreach {rule boxes} $why { puts "RULE: $rule  ([llength $boxes] boxes)" }
quit -noprompt
