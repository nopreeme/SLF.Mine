# Runs as a hoglin: turns it into a Quad Beetle, the giant four-horned beetle of the Prismatic Forest Grotto. From the series:
# over 5 metres long; it flies straight ahead spinning like a drill, through monsters and all; its shell takes many blows before it
# cracks, and whoever then aims for the opening hurts it badly. So here: slf.shell counts the blows the shell still takes.
execute store result score @s slf.mob_level run random value 26..32
execute if score #spawn_lv slf.mob_level matches 1.. run scoreboard players operation @s slf.mob_level = #spawn_lv slf.mob_level
scoreboard players set #spawn_lv slf.mob_level 0
data merge entity @s {Age:0,IsImmuneToZombification:1b,CannotBeHunted:1b,Silent:1b,DeathLootTable:"slf:quad_beetle_drops",CustomNameVisible:1b}
tag @s add slf.mob
tag @s add slf.quad_beetle
tag @s add slf.seen
# its hurt time is read from the first tick on (mob/flash/check): a blow against the shell has to count at once
tag @s add slf.flash_mob
attribute @s minecraft:scale base set 1.75
attribute @s minecraft:movement_speed base set 0.24
attribute @s minecraft:armor base set 20
attribute @s minecraft:armor_toughness base set 8
attribute @s minecraft:knockback_resistance base set 0.8
attribute @s minecraft:step_height base set 1.1
scoreboard players set @s slf.shell 8
# Stats from level: health 50 + level (76-82), attack 4 + level/4 (10-12); the drill does 5 more
scoreboard players operation #hp slf.tmp = @s slf.mob_level
scoreboard players add #hp slf.tmp 50
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
scoreboard players operation #atk slf.tmp = @s slf.mob_level
scoreboard players set #d slf.tmp 4
scoreboard players operation #atk slf.tmp /= #d slf.tmp
scoreboard players add #atk slf.tmp 4
execute store result storage slf:mob atk int 1 run scoreboard players get #atk slf.tmp
execute store result storage slf:mob lv int 1 run scoreboard players get @s slf.mob_level
data modify storage slf:mob name set value "Quad Beetle"
data modify storage slf:mob color set value "aqua"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
scoreboard players set @s slf.beetle -40
function slf:mob/body/quad_beetle
