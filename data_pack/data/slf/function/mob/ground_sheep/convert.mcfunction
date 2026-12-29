# Runs as a hoglin: turns it into a Ground Sheep, the horned ram of the high ground in the Diremarsh. The series says little:
# it is common there, fast, and shrill, and Sunraku beats it by striking when it stops to turn. So here: it charges
# (mob/ground_sheep/tick), its wool takes the edge off blows (armour 10), and when it has stopped it has no armour at all.
# Why a hoglin: hostile, awake by day, and it already hits by tossing its head. It never turns into a zoglin.
execute store result score @s slf.mob_level run random value 14..20
# (on the map: by the distance from Secondil)
execute unless score #spawn_lv slf.mob_level matches 1.. run function slf:mob/by_distance {town:"secondil",lo:14,hi:20,near:200,step:140}
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {Age:0,IsImmuneToZombification:1b,CannotBeHunted:1b,Silent:1b,DeathLootTable:"slf:ground_sheep_drops",CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.ground_sheep
tag @s add slf.seen
attribute @s minecraft:scale base set 1.3
attribute @s minecraft:movement_speed base set 0.32
attribute @s minecraft:armor base set 10
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 20 + 4 a level (76-100), attack 3 + 1/3 a level (7-9); a charge does 4 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 4
scoreboard players operation #hp slf.tmp *= #k slf.tmp
scoreboard players add #hp slf.tmp 20
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 3
scoreboard players operation #atk slf.tmp /= #k slf.tmp
scoreboard players add #atk slf.tmp 3
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Ground Sheep"
data modify storage slf:mob color set value "light_purple"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
# the first charge comes almost at once
scoreboard players set @s slf.sheep -10
function slf:mob/body/ground_sheep
