# Runs as a bee: turns it into an Empire Bee Queen. She commands the others (mob/empire_bee_queen/tick).
execute store result score @s slf.mob_level run random value 33..36
data merge entity @s {DeathLootTable:"slf:empire_bee_queen_drops"}
tag @s add slf.empire_bee_queen
data modify storage slf:mob name set value "Empire Bee Queen"
data modify storage slf:mob color set value "gold"
# Stats from level: health 60 + level x 2 (126-132), attack 5 + level/5 (11-12)
scoreboard players set #hp slf.tmp 60
scoreboard players operation #hp slf.tmp += @s slf.mob_level
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation #hp slf.tmp -= @s slf.mob_level
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation #hp slf.tmp += #spawn_lv slf.mob_level
scoreboard players set #atk slf.tmp 5
scoreboard players set #half slf.tmp 1
scoreboard players set #part slf.tmp 5
function slf:mob/empire_bee/convert
attribute @s minecraft:scale base set 4
attribute @s minecraft:flying_speed base set 0.6
attribute @s minecraft:armor base set 6
attribute @s minecraft:knockback_resistance base set 0.7
# her first command comes as soon as she has prey; three of them bring new Hunters
scoreboard players set @s slf.call 0
scoreboard players set @s slf.brood 3
function slf:mob/body/empire_bee_queen
