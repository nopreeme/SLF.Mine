# Every tick as the body with the bow: every 4 seconds it aims at the nearest player, and an arrow of grudge comes down where they stand.
scoreboard players add @s slf.timer 1
execute if score @s slf.timer matches ..79 run return 0
execute if score @s slf.timer matches 80 unless entity @p[gamemode=!creative,gamemode=!spectator,distance=..28] run return run scoreboard players set @s slf.timer 40
execute if score @s slf.timer matches 80 run tag @s add slf.ls_draw
execute if score @s slf.timer matches 80..86 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..28] feet run rotate @s ~ 0
execute if score @s slf.timer matches 84 run playsound minecraft:item.crossbow.loading_middle hostile @a[distance=..32] ~ ~ ~ 1 0.6
execute if score @s slf.timer matches 86 at @p[gamemode=!creative,gamemode=!spectator,distance=..28] run function slf:mob/boss/strike/place {kind:"grudge",by:"lich",x:0,z:0}
execute if score @s slf.timer matches 102 run playsound minecraft:entity.arrow.shoot hostile @a[distance=..32] ~ ~ ~ 1 0.6
execute if score @s slf.timer matches 108.. run tag @s remove slf.ls_draw
execute if score @s slf.timer matches 108.. run scoreboard players set @s slf.timer 0
