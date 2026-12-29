# As a Wyvern Zombie coming down, at it: everyone within 2.2 blocks of the spot is hurt (its attack + 4) and cursed. The next pounce is 5 seconds away.
function slf:mob/wyvern_zombie/mine
tag @s remove slf.wz_leap
data merge entity @s {NoAI:0b,Motion:[0d,0d,0d]}
scoreboard players set @s slf.wyv -100
execute at @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] run function slf:fx/wyvern_land
playsound minecraft:entity.skeleton_horse.death hostile @a ~ ~ ~ 1.5 1.5
playsound minecraft:entity.generic.big_fall hostile @a ~ ~ ~ 2 0.6
execute store result score #cut slf.wyv run attribute @s minecraft:attack_damage base get
scoreboard players add #cut slf.wyv 4
execute store result storage slf:mob cut.damage int 1 run scoreboard players get #cut slf.wyv
tag @s add slf.wz_biter
execute at @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] as @a[gamemode=!creative,gamemode=!spectator,distance=..2.2] run function slf:mob/wyvern_zombie/bitten with storage slf:mob cut
tag @s remove slf.wz_biter
kill @e[type=minecraft:marker,tag=slf.wz_mine,limit=1]
