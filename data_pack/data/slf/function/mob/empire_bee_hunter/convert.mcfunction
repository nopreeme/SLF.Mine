# Runs as a bee: turns it into an Empire Bee Hunter. It attacks every player it sees.
execute store result score @s slf.mob_level run random value 20..25
data merge entity @s {DeathLootTable:"slf:empire_bee_hunter_drops"}
tag @s add slf.empire_bee_hunter
data modify storage slf:mob name set value "Empire Bee Hunter"
data modify storage slf:mob color set value "yellow"
# Stats from level: health 14 + level/2, attack 2 + level/5
scoreboard players set #hp slf.tmp 14
scoreboard players set #atk slf.tmp 2
scoreboard players set #half slf.tmp 2
scoreboard players set #part slf.tmp 5
function slf:mob/empire_bee/convert
attribute @s minecraft:flying_speed base set 0.75
function slf:mob/body/empire_bee
