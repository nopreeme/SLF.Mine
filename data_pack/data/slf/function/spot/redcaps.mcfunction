# As a player on patrol, at the Redcaps' camp at night: the first wave, and the two guards who went ahead.
scoreboard players operation #me slf.pid = @s slf.pid
scoreboard players set #here slf.tmp 0
execute as @e[type=minecraft:marker,tag=slf.reeds_camp,distance=..16] if score @s slf.pid = #me slf.pid run scoreboard players set #here slf.tmp 1
execute if score #here slf.tmp matches 1 run return 0
function slf:quest/reeds/camp
execute positioned ~5 ~ ~5 run function slf:spot/guard
execute positioned ~-5 ~ ~5 run function slf:spot/guard
scoreboard players operation @e[tag=slf.scene_new] slf.pid = #me slf.pid
tag @e[tag=slf.scene_new] remove slf.scene_new
playsound minecraft:item.goat_horn.sound.2 hostile @s ~ ~ ~ 2 0.8
