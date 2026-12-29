# As a new Wanderer: dropped into the Rampant Forest.
scoreboard players set @s slf.wtry 0
execute if data storage slf:world forest run function slf:wanderer/drop_at with storage slf:world forest
execute unless data storage slf:world forest at @s run function slf:wanderer/drop
tellraw @s {"text":"You wake among the trees with nothing but your gear. Somewhere beyond the forest is Secondil. Don't die before you sleep there.","color":"dark_green","italic":true}
playsound minecraft:ambient.cave ambient @s ~ ~ ~ 1 0.8
