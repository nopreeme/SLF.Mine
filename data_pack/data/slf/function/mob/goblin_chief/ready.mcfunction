# As a Goblin Chief that may cry again, at it.
scoreboard players set #go slf.cry 0
execute on target if entity @s[distance=..12,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.cry 1
execute if score #go slf.cry matches 0 run return 0
scoreboard players set @s slf.cry 1
tag @s add slf.gc_roar
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:entity.ravager.ambient hostile @a ~ ~ ~ 1.2 1.5
particle minecraft:angry_villager ~ ~1.9 ~ 0.3 0.2 0.3 0 3
