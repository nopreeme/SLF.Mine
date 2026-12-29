# Runs as a bee that becomes an Empire Bee (mob/empire_bee_<worker, hunter, queen>/convert): what all three share.
# In: storage slf:mob name, color; #hp, #atk slf.tmp: health and attack at level 0; #half, #part: levels for one more point of each.
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
# an age keeps players from breeding them, and they never go into a hive (they would take the hive's place of real bees)
data merge entity @s {Age:2000000000,CannotEnterHiveTicks:2000000000,CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.seen
tag @s add slf.empire_bee
tag @s add slf.flash_mob
attribute @s minecraft:follow_range base set 24
scoreboard players operation #lv slf.tmp = @s slf.mob_level
scoreboard players operation #lv slf.tmp /= #half slf.tmp
scoreboard players operation #hp slf.tmp += #lv slf.tmp
scoreboard players operation #lv slf.tmp = @s slf.mob_level
scoreboard players operation #lv slf.tmp /= #part slf.tmp
scoreboard players operation #atk slf.tmp += #lv slf.tmp
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.bee 10
