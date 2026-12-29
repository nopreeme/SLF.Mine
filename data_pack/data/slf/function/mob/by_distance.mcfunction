# Macro: the level a monster here should have (#spawn_lv), as anything at the place: the farther from a town, the stronger.
#   town: whose mark to measure from; near: how far out it starts to rise; step: blocks for one level more; lo, hi: the limits. One level up or down is luck.
# Without that town's mark (a world that isn't the map) #spawn_lv stays 0, and the monster rolls its own level.
scoreboard players set #spawn_lv slf.mob_level 0
$execute unless entity @e[type=minecraft:marker,tag=slf.area.$(town)] run return 0
$execute store result score #far slf.tmp run data get entity @e[type=minecraft:marker,tag=slf.area.$(town),limit=1] Pos[0]
$execute store result score #far_z slf.tmp run data get entity @e[type=minecraft:marker,tag=slf.area.$(town),limit=1] Pos[2]
execute store result score #here slf.tmp run data get entity @s Pos[0]
scoreboard players operation #far slf.tmp -= #here slf.tmp
execute store result score #here slf.tmp run data get entity @s Pos[2]
scoreboard players operation #far_z slf.tmp -= #here slf.tmp
scoreboard players set #here slf.tmp -1
execute if score #far slf.tmp matches ..-1 run scoreboard players operation #far slf.tmp *= #here slf.tmp
execute if score #far_z slf.tmp matches ..-1 run scoreboard players operation #far_z slf.tmp *= #here slf.tmp
scoreboard players operation #far slf.tmp > #far_z slf.tmp
$scoreboard players remove #far slf.tmp $(near)
execute if score #far slf.tmp matches ..-1 run scoreboard players set #far slf.tmp 0
$scoreboard players set #here slf.tmp $(step)
scoreboard players operation #far slf.tmp /= #here slf.tmp
execute store result score #spawn_lv slf.mob_level run random value -1..1
scoreboard players operation #spawn_lv slf.mob_level += #far slf.tmp
$scoreboard players add #spawn_lv slf.mob_level $(lo)
$execute if score #spawn_lv slf.mob_level matches ..$(lo) run scoreboard players set #spawn_lv slf.mob_level $(lo)
$execute if score #spawn_lv slf.mob_level matches $(hi).. run scoreboard players set #spawn_lv slf.mob_level $(hi)
