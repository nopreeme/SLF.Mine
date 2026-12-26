# Macro: a marker and its warning ring, here.
$summon minecraft:marker ~ ~ ~ {Tags:["slf.strike","slf.$(kind)","slf.strike_new"]}
scoreboard players set @e[tag=slf.strike_new] slf.frame 0
tag @e[tag=slf.strike_new] remove slf.strike_new
$execute rotated ~ 0 run function slf:fx/$(by)_$(kind)_warn
