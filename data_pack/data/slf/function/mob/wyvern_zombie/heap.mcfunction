# As a heap of bones, at it. A holy blow ends it at once.
execute if score @s slf.hurt matches 8.. on attacker if entity @s[type=minecraft:player] if function slf:holy/blow run tag @s add slf.wz_holy
execute if entity @a[tag=slf.wz_holy] run return run function slf:mob/wyvern_zombie/smite
scoreboard players add @s slf.wyv 1
execute if score @s slf.wyv matches 220..259 run particle minecraft:dust{color:[0.42,0.12,0.6],scale:1.8} ~ ~0.5 ~ 0.9 0.3 0.9 0 2
execute if score @s slf.wyv matches 260 run tag @s add slf.wz_wake
execute if score @s slf.wyv matches 260 run tag @s remove slf.wz_heap
execute if score @s slf.wyv matches 260 run playsound minecraft:entity.skeleton_horse.ambient hostile @a ~ ~ ~ 2 0.6
execute if score @s slf.wyv matches 236..272 if predicate {condition:"minecraft:random_chance",chance:0.3} run playsound minecraft:entity.skeleton.step hostile @a ~ ~ ~ 1.5 0.7
execute if score @s slf.wyv matches 280.. run function slf:mob/wyvern_zombie/rise
