# Runs as a zombie: turns it into a Redcap Goblin (design doc V9, Diremarsh): a disciplined goblin in a deep red hood
# with a forged iron axe. Higher HP, faster, night only (leaves at dawn), calls other Redcaps when hurt (mob/redcap/*).
# Called by spawn and mob/zombie_seen.
# Body: a zombie at 0.6 size (goblin height), drawn as a 3D model (mob/body/redcap).
execute store result score @s slf.mob_level run random value 14..22
# (on the map: by the distance from Secondil)
execute unless score #spawn_lv slf.mob_level matches 1.. run function slf:mob/by_distance {town:"secondil",lo:14,hi:22,near:200,step:110}
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,DeathLootTable:"slf:red_hat_goblin_drops",CustomNameVisible:1b,drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f}}
tag @s add slf.mob
tag @s add slf.red_hat_goblin
tag @s add slf.night_mob
tag @s add slf.seen
attribute @s minecraft:scale base set 0.6
attribute @s minecraft:movement_speed base set 0.3
attribute @s minecraft:spawn_reinforcements base set 0
# Stats from level: health 10 + 3 a level (52-76), attack 1 + 1/3 a level (5-8)
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 3
scoreboard players operation #hp slf.tmp *= #k slf.tmp
scoreboard players add #hp slf.tmp 10
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 3
scoreboard players operation #atk slf.tmp /= #k slf.tmp
scoreboard players add #atk slf.tmp 1
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Redcap Goblin"
data modify storage slf:mob color set value "red"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
function slf:mob/body/redcap
