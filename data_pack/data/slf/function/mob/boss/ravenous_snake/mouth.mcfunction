# Runs as the snake every tick: with its prey within 5 blocks its mouth opens and shuts, once a second (half of it open).
scoreboard players set #do slf.pose 0
execute on target if entity @s[distance=..5] run scoreboard players set #do slf.pose 1
execute if score #do slf.pose matches 0 if score @s slf.pose matches 0 run return 0
execute if score #do slf.pose matches 0 run scoreboard players set @s slf.pose 0
execute if score #do slf.pose matches 1 run scoreboard players add @s slf.pose 1
execute if score @s slf.pose matches 21.. run scoreboard players set @s slf.pose 1
execute if score @s slf.pose matches 1 run data modify entity @e[tag=slf.seg0,limit=1] item.components."minecraft:item_model" set value "slf:ravenous_snake_head_bite"
execute if score @s slf.pose matches 0 run data modify entity @e[tag=slf.seg0,limit=1] item.components."minecraft:item_model" set value "slf:ravenous_snake_head"
execute if score @s slf.pose matches 11 run data modify entity @e[tag=slf.seg0,limit=1] item.components."minecraft:item_model" set value "slf:ravenous_snake_head"
