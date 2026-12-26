# As the head's main bone: the coils slither while the snake moves and hardly stir while it does not (slf.hurt counts their ticks).
execute if score #go slf.pose matches 1 unless entity @s[tag=slf.slithering] run scoreboard players set @s slf.hurt 0
execute if score #go slf.pose matches 0 if entity @s[tag=slf.slithering] run scoreboard players set @s slf.hurt 0
execute if score #go slf.pose matches 1 run tag @s add slf.slithering
execute if score #go slf.pose matches 0 run tag @s remove slf.slithering
execute if score #go slf.pose matches 1 run return run function slf:mob/rig/ravenous_snake_coils/slither
function slf:mob/rig/ravenous_snake_coils/rest
