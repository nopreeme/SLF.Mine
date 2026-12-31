# STR, as a player whose points changed: 0.3 attack damage each, counted up to 20 points.
execute store result score #v slf.tmp run scoreboard players get @s slf.stat.str
execute if score #v slf.tmp matches 21.. run scoreboard players set #v slf.tmp 20
execute if score #v slf.tmp matches ..-1 run scoreboard players set #v slf.tmp 0
execute store result storage slf:stats str double 0.3 run scoreboard players get #v slf.tmp
attribute @s minecraft:attack_damage modifier remove slf:str
function slf:stats/apply_str_set with storage slf:stats
scoreboard players operation @s slf.str_was = @s slf.stat.str
