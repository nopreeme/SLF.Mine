# As a Wyvern Zombie: tags its own landing spot (slf.wz_mine).
tag @e[type=minecraft:marker,tag=slf.wz_mine] remove slf.wz_mine
scoreboard players operation #me slf.wyv_id = @s slf.wyv_id
execute as @e[type=minecraft:marker,tag=slf.wz_spot] if score @s slf.wyv_id = #me slf.wyv_id run tag @s add slf.wz_mine
