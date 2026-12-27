# A plain book: some of the pack's own items are books underneath, and those are not taken.
execute store result score #a slf.tmp run clear @s minecraft:book[minecraft:item_model="minecraft:book",!minecraft:custom_model_data] 0
execute store result score #b slf.tmp run clear @s minecraft:lapis_lazuli 0
execute store result score #c slf.tmp run clear @s minecraft:carrot 0
execute unless score #a slf.tmp matches 1.. run return run function slf:dialog/say/book_more
execute unless score #b slf.tmp matches 8.. run return run function slf:dialog/say/book_more
execute unless score #c slf.tmp matches 16.. run return run function slf:dialog/say/book_more
clear @s minecraft:book[minecraft:item_model="minecraft:book",!minecraft:custom_model_data] 1
clear @s minecraft:lapis_lazuli 8
clear @s minecraft:carrot 16
scoreboard players set @s slf.q.book 2
scoreboard players add @s slf.exp 120
scoreboard players add @s slf.mahni 40
function slf:give/health_potion
function slf:give/health_potion
effect give @s minecraft:jump_boost 180 1
effect give @s minecraft:speed 180 0
particle minecraft:enchant ~ ~1 ~ 0.4 0.6 0.4 0.5 60
function slf:dialog/say/book_end
function slf:dialog/done/book
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
