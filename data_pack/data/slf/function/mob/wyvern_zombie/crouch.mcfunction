# As a Wyvern Zombie crouching, at it: it turns with its prey until tick 14. Then a ring shows where it will land, 22 ticks later.
execute if score @s slf.wyv matches ..14 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..14] feet run rotate @s ~ 0
execute if score @s slf.wyv matches 14 at @p[gamemode=!creative,gamemode=!spectator,distance=..14] run function slf:mob/wyvern_zombie/spot
execute if score @s slf.wyv matches 14 run scoreboard players operation @e[type=minecraft:marker,tag=slf.wz_new] slf.wyv_id = @s slf.wyv_id
execute if score @s slf.wyv matches 14 run tag @e[type=minecraft:marker,tag=slf.wz_new] remove slf.wz_new
execute unless score @s slf.wyv matches 24 run return 0
tag @s remove slf.wz_crouch
tag @s add slf.wz_leap
playsound minecraft:entity.phantom.swoop hostile @a ~ ~ ~ 2 0.7
playsound minecraft:entity.skeleton_horse.hurt hostile @a ~ ~ ~ 1.5 1.4
