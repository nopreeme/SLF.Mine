# Runs as a zombie: turns it into General Dullahan, the headless knight on the headless horse from the Canyon of the Ancient Souls.
# From the series: a rare encounter among the canyon's undead; its great sword, the Decapitator, does more to a neck. So here its
# charge cuts at the height of a neck: who ducks is missed (mob/general_dullahan/tick).
# It stays undead: healing potions hurt it and Smite works.
execute store result score @s slf.mob_level run random value 42..48
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,Silent:1b,CanPickUpLoot:0b,DeathLootTable:"slf:general_dullahan_drops",CustomNameVisible:1b,drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f,offhand:0.0f}}
tag @s add slf.mob
tag @s add slf.general_dullahan
tag @s add slf.night_mob
tag @s add slf.seen
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 1.7
attribute @s minecraft:movement_speed base set 0.32
attribute @s minecraft:follow_range base set 40
attribute @s minecraft:spawn_reinforcements base set 0
attribute @s minecraft:armor base set 14
attribute @s minecraft:knockback_resistance base set 0.9
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 100 + level x 2 (184-196), attack 4 + level/4 (14-16); the charge does 10 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players operation #hp slf.tmp += @s slf.mob_level
scoreboard players add #hp slf.tmp 100
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #d slf.tmp 4
scoreboard players operation #atk slf.tmp /= #d slf.tmp
scoreboard players add #atk slf.tmp 4
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "General Dullahan"
data modify storage slf:mob color set value "light_purple"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.ride -60
function slf:mob/body/general_dullahan
