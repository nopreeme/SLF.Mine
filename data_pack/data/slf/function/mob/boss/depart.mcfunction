# Runs as a night boss at dawn: it leaves (dies without loot, so nobody gets a free drop).
tellraw @a[distance=..96] ["",{"selector":"@s"},{"text":" vanishes with the dawn.","color":"gray","italic":true}]
particle minecraft:large_smoke ~ ~1 ~ 1 1 1 0.05 60
data modify entity @s DeathLootTable set value "minecraft:empty"
tag @s remove slf.mob
# Its body goes with it at once: it did not die
execute if entity @s[tag=slf.boss_lycagon] at @e[tag=slf.lycagon_part] run particle minecraft:large_smoke ~ ~1.5 ~ 1 1 1 0.03 6
execute if entity @s[tag=slf.boss_lycagon] run kill @e[tag=slf.lycagon_part]
execute if entity @s[tag=slf.boss_lycagon] run kill @e[tag=slf.strike,tag=slf.claws]
kill @s
