# Runs as a zombie: turns it into a Goblin Chief, who leads a goblin camp (mob/camp). Ours: the series has goblins, but no chief.
# It counts as a goblin for Clearing the Outskirts. Its war cry makes the goblins around it fast and strong, unless somebody hits it while it draws breath.
execute store result score @s slf.mob_level run random value 10..13
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,DeathLootTable:"slf:goblin_chief_drops",CustomNameVisible:1b,drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f}}
tag @s add slf.mob
tag @s add slf.goblin_chief
tag @s add slf.forest_mob
tag @s add slf.seen
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 0.85
attribute @s minecraft:movement_speed base set 0.24
attribute @s minecraft:knockback_resistance base set 0.5
attribute @s minecraft:spawn_reinforcements base set 0
# Stats from level: health 30 + 5 a level (80-95), attack 2 + 1/3 a level (5-6)
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 5
scoreboard players operation #hp slf.tmp *= #k slf.tmp
scoreboard players add #hp slf.tmp 30
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #k slf.tmp 3
scoreboard players operation #atk slf.tmp /= #k slf.tmp
scoreboard players add #atk slf.tmp 2
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Goblin Chief"
data modify storage slf:mob color set value "gold"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.cry -60
function slf:mob/body/goblin_chief
