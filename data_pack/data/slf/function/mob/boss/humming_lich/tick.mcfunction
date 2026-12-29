# Every tick while the Humming Lich's body exists (skills/tick): the body follows the hitbox and moves on every 2 ticks.
execute unless entity @e[tag=slf.humming_lich,limit=1] run return run function slf:mob/boss/humming_lich/gone
execute as @e[tag=slf.lich_part] at @e[tag=slf.humming_lich,limit=1] run tp @s ~ ~ ~ ~ 0
execute as @e[type=minecraft:husk,tag=slf.lich_shade] at @s run function slf:mob/boss/humming_lich/shade/tick
# (one that is dying can only be found through the body riding it)
execute as @e[type=minecraft:item_display,tag=slf.body_humming_lich_shade,tag=!slf.counted] on vehicle unless data entity @s {DeathTime:0s} run function slf:mob/boss/humming_lich/shade/last
# what its other bodies suffered, it suffers too (as soon as it can be hurt again)
execute if score #pain slf.hp_was matches 1.. as @e[tag=slf.humming_lich,limit=1] unless score @s slf.hurt matches 1.. at @s run function slf:mob/boss/humming_lich/pain
scoreboard players add #lich slf.pose 1
execute if score #lich slf.pose matches 2.. as @e[tag=slf.main_humming_lich,limit=1] run function slf:mob/boss/humming_lich/act
execute as @e[tag=slf.humming_lich,limit=1] at @s run function slf:mob/boss/bar {id:"humming_lich"}
