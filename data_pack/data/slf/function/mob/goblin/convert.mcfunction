# Runs as a zombie: turns it into a Goblin, a small, quick, big-eared forest raider with a stone axe. Called by spawn and mob/zombie_seen.
# Body: a zombie at 0.6 size (goblin height), drawn as a 3D model (mob/body/goblin).
execute store result score @s slf.mob_level run random value 3..10
# (on the map: by the distance from Firstia)
execute unless score #spawn_lv slf.mob_level matches 1.. run function slf:mob/by_distance {town:"firstia",lo:3,hi:10,near:120,step:105}
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,DeathLootTable:"slf:goblin_drops",CustomNameVisible:1b,drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f}}
tag @s add slf.mob
tag @s add slf.goblin
tag @s add slf.forest_mob
tag @s add slf.seen
attribute @s minecraft:scale base set 0.6
attribute @s minecraft:movement_speed base set 0.26
attribute @s minecraft:spawn_reinforcements base set 0
# Stats from level: health 10 + 4 a level (22-50), attack 1 + 1/2 a level (2-6)
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 4
scoreboard players operation #hp slf.tmp *= #k slf.tmp
scoreboard players add #hp slf.tmp 10
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 2
scoreboard players operation #atk slf.tmp /= #k slf.tmp
scoreboard players add #atk slf.tmp 1
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Goblin"
data modify storage slf:mob color set value "green"
function slf:mob/apply_stats with storage slf:mob
execute store result storage slf:mob steady double 0.05 run scoreboard players get @s slf.mob_level
function slf:mob/steady with storage slf:mob
function slf:mob/level_tags
function slf:mob/body/goblin
