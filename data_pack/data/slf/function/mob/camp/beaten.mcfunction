# As a camp's marker, at it: the last of its goblins has fallen. The chest opens.
scoreboard players set @s slf.camp 2
execute store result score @s slf.camp_t run time query gametime
setblock ~ ~ ~ minecraft:air
setblock ~ ~ ~ minecraft:chest{CustomName:{"text":"Goblins' Loot"},LootTable:"slf:goblin_camp"}
playsound minecraft:block.chest.open block @a ~ ~ ~ 1.5 0.9
playsound minecraft:ui.toast.challenge_complete player @a[distance=..40] ~ ~ ~ 0.4 1.5
particle minecraft:wax_on ~ ~0.7 ~ 0.4 0.4 0.4 1 20
# 60 EXP for everyone who was there: a camp is the way to be ready for the snake (tests/test_balance.py)
execute as @a[distance=..40,gamemode=!creative,gamemode=!spectator,tag=slf.class_chosen] run scoreboard players add @s slf.exp 60
execute as @a[distance=..40,gamemode=!creative,gamemode=!spectator] run function slf:ui/notice/camp_beaten
