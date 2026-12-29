# Runs as a hoglin: turns it into a Golden Scorpion. From the series: a rare Crystal Scorpion that hunts its own kind by night;
# bigger, faster and smarter, but with a weaker shell; it sprays an erosive poison, heals in the moonlight while it stands still,
# and its stinger can be cut off. (The numbers are ours.) It shares the charge and the sting of mob/crystal_scorpion.
execute store result score @s slf.mob_level run random value 115..120
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {Age:0,IsImmuneToZombification:1b,CannotBeHunted:1b,Silent:1b,DeathLootTable:"slf:golden_scorpion_drops",CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.golden_scorpion
tag @s add slf.seen
tag @s add slf.night_mob
# its hurt time is read from the first tick on (mob/flash/check): a blow ends its rest in the moonlight
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 2.3
attribute @s minecraft:movement_speed base set 0.38
attribute @s minecraft:follow_range base set 40
attribute @s minecraft:armor base set 12
attribute @s minecraft:armor_toughness base set 6
attribute @s minecraft:knockback_resistance base set 1
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 200 + level x 2 (430-440), attack level/5 (23-24)
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players operation #hp slf.tmp += @s slf.mob_level
scoreboard players add #hp slf.tmp 200
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #d slf.tmp 5
scoreboard players operation #atk slf.tmp /= #d slf.tmp
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Golden Scorpion"
data modify storage slf:mob color set value "gold"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.scorp -40
scoreboard players set @s slf.moon 0
# how much its stinger can take while it is stuck in the ground
scoreboard players set @s slf.gold 60
function slf:mob/body/golden_scorpion
