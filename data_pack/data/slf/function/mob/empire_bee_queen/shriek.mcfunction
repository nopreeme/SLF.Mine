# The Queen's command, at her. Up to three times she first calls two new Hunters, if fewer than six bees are left.
playsound minecraft:entity.allay.death hostile @a ~ ~ ~ 3 0.5
playsound minecraft:entity.bee.sting hostile @a ~ ~ ~ 3 0.5
particle minecraft:sonic_boom ~ ~1.8 ~ 0 0 0 0 1
function slf:vfx/bee_queen_shriek
execute store result score #bees slf.bee if entity @e[type=minecraft:bee,tag=slf.empire_bee,tag=!slf.empire_bee_queen,distance=..32]
execute if score #bees slf.bee matches ..5 if score @s slf.brood matches 1.. run function slf:mob/empire_bee_queen/brood
execute as @e[type=minecraft:bee,tag=slf.empire_bee,tag=!slf.empire_bee_queen,distance=..32] at @s run function slf:mob/empire_bee/commanded
