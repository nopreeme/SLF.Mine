# Runs as a new fireball near Siegwurm: if it is his, his jaws snap forward now (tick 18 of the movement).
tag @s add slf.breathed
scoreboard players set #mine slf.pose 0
execute on origin if entity @s[tag=slf.boss_siegwurm] run scoreboard players set #mine slf.pose 1
execute unless score #mine slf.pose matches 1 run return 0
scoreboard players set @e[tag=slf.main_siegwurm] slf.timer 0
scoreboard players set @e[tag=slf.main_siegwurm] slf.pose 2
scoreboard players set @e[tag=slf.main_siegwurm] slf.frame 18
execute at @s run playsound minecraft:entity.ender_dragon.shoot hostile @a[distance=..64] ~ ~ ~ 2 0.8
execute at @s run particle minecraft:flame ~ ~ ~ 0.5 0.5 0.5 0.08 40
execute at @s rotated ~ 0 run function slf:vfx/siegwurm_breath
