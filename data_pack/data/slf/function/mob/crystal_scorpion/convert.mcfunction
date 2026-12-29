# Runs as a hoglin: turns it into a Crystal Scorpion of the Crystal Nest Cliff. From the series: about 7 metres tall, all of pure
# white crystal, without eyes, well over level 100. They lie hidden among the crystals of the cliff, attack from ambush and in
# swarms, charge straight ahead and strike with claws and sting. (The numbers are ours, and so is that the sting gets stuck.)
execute store result score @s slf.mob_level run random value 101..110
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {Age:0,IsImmuneToZombification:1b,CannotBeHunted:1b,Silent:1b,DeathLootTable:"slf:crystal_scorpion_drops",CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.crystal_scorpion
tag @s add slf.seen
# its hurt time is read from the first tick on (mob/flash/check): a blow wakes it
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 1.9
attribute @s minecraft:movement_speed base set 0.3
attribute @s minecraft:follow_range base set 32
attribute @s minecraft:armor base set 18
attribute @s minecraft:armor_toughness base set 10
attribute @s minecraft:knockback_resistance base set 1
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 130 + level (231-240), attack level/5 (20-22); its charge does 6 more, its sting 12 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players add #hp slf.tmp 130
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #d slf.tmp 5
scoreboard players operation #atk slf.tmp /= #d slf.tmp
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Crystal Scorpion"
data modify storage slf:mob color set value "white"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.scorp -40
function slf:mob/body/crystal_scorpion
