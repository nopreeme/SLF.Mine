# Runs as a hoglin: turns it into an Almiraj, the one-horned rabbit of the Rampant Forest. From the series (web novel chapters 5 to 7):
# only that it is common there, and that it drops meat. Ours: its look (after the legend it is named for), and that its horn gets stuck
# in whatever it runs into. Why a hoglin: hostile, awake by day, and it already hits by tossing its head.
execute store result score @s slf.mob_level run random value 3..9
# (on the map: by the distance from Firstia)
execute unless score #spawn_lv slf.mob_level matches 1.. run function slf:mob/by_distance {town:"firstia",lo:3,hi:9,near:120,step:120}
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {Age:0,IsImmuneToZombification:1b,CannotBeHunted:1b,Silent:1b,DeathLootTable:"slf:almiraj_drops",CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.almiraj
tag @s add slf.forest_mob
tag @s add slf.seen
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 0.6
attribute @s minecraft:movement_speed base set 0.34
attribute @s minecraft:follow_range base set 16
attribute @s minecraft:attack_knockback base set 0
attribute @s minecraft:knockback_resistance base set 0
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 8 + 3 a level (17-35), attack 1 + 1/2 a level (2-5); a charge does 3 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 3
scoreboard players operation #hp slf.tmp *= #k slf.tmp
scoreboard players add #hp slf.tmp 8
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 2
scoreboard players operation #atk slf.tmp /= #k slf.tmp
scoreboard players add #atk slf.tmp 1
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Almiraj"
data modify storage slf:mob color set value "yellow"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.alm -20
function slf:mob/body/almiraj
