# Runs as whoever hits something with a Marsh Dagger (enchantment slf:marsh_dagger). After a critical hit (made while falling, not
# sprinting) the dagger wears half as fast for ten seconds: every second point of wear is taken back.
execute unless entity @s[type=minecraft:player] run return 0
execute store result score #now slf.tmp run time query gametime
execute if predicate slf:falling_hit run function slf:mob/marsh_dagger/critical
execute unless score @s slf.marsh_t > #now slf.tmp run return 0
scoreboard players add @s slf.marsh_n 1
execute unless score @s slf.marsh_n matches 2.. run return 0
scoreboard players set @s slf.marsh_n 0
execute store result score #wear slf.tmp run data get entity @s SelectedItem.components."minecraft:damage"
execute unless score #wear slf.tmp matches 1.. run return 0
execute store result storage slf:marsh_dagger wear int 1 run scoreboard players remove #wear slf.tmp 1
function slf:mob/marsh_dagger/spare with storage slf:marsh_dagger
