load cap_side
select top cell
gds write cap_side.gds
puts "GDS_WRITTEN"
puts [box values]
quit -noprompt
