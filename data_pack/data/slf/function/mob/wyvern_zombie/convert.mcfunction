# Runs as a zombie: turns it into a Wyvern Zombie, the common undead of the Canyon of the Ancient Souls: a small dragon of nothing but bones.
# From the series: only its look, and that it is undead and common there. Ours: its pounce, the curse, and that it puts itself together again.
# It stays undead: healing potions hurt it and Smite works.
execute store result score @s slf.mob_level run random value 40..46
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,Silent:1b,CanPickUpLoot:0b,DeathLootTable:"slf:wyvern_zombie_drops",CustomNameVisible:1b,drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f,offhand:0.0f}}
tag @s add slf.mob
tag @s add slf.wyvern_zombie
tag @s add slf.night_mob
tag @s add slf.seen
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 1.15
attribute @s minecraft:movement_speed base set 0.3
attribute @s minecraft:follow_range base set 32
attribute @s minecraft:spawn_reinforcements base set 0
attribute @s minecraft:knockback_resistance base set 0.4
attribute @s minecraft:step_height base set 1.1
# Stats from level: health 50 + level (90-96), attack 4 + level/5 (12-13); the pounce does 4 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players add #hp slf.tmp 50
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #d slf.tmp 5
scoreboard players operation #atk slf.tmp /= #d slf.tmp
scoreboard players add #atk slf.tmp 4
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Wyvern Zombie"
data modify storage slf:mob color set value "light_purple"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.wyv -40
scoreboard players add #next slf.wyv_id 1
scoreboard players operation @s slf.wyv_id = #next slf.wyv_id
function slf:mob/body/wyvern_zombie
