load comp18
select top cell
drc euclidean on
drc style drc(full)
drc check
drc catchup
foreach {rule boxes} [drc listall why] { puts "RULE: $rule" ; foreach b $boxes {puts "BOX $b"} }
quit -noprompt
