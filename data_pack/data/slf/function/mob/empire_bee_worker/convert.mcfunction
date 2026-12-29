# Runs as a bee: turns it into an Empire Bee Worker. It gathers pollen and leaves people alone, but stings back if it is hit.
execute store result score @s slf.mob_level run random value 18..22
data merge entity @s {DeathLootTable:"slf:empire_bee_worker_drops"}
tag @s add slf.empire_bee_worker
data modify storage slf:mob name set value "Empire Bee Worker"
data modify storage slf:mob color set value "yellow"
# Stats from level: health 10 + level/2, attack 1 + level/5
scoreboard players set #hp slf.tmp 10
scoreboard players set #atk slf.tmp 1
scoreboard players set #half slf.tmp 2
scoreboard players set #part slf.tmp 5
function slf:mob/empire_bee/convert
attribute @s minecraft:flying_speed base set 0.75
function slf:mob/body/empire_bee
