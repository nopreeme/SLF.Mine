execute store result score #a slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:mud_digger_tooth"] 0
execute store result score #b slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:digger_hide"] 0
execute store result score #c slf.tmp run clear @s minecraft:iron_ingot 0
execute unless score #a slf.tmp matches 1.. run return run function slf:dialog/say/horn_more
execute unless score #b slf.tmp matches 1.. run return run function slf:dialog/say/horn_more
execute unless score #c slf.tmp matches 8.. run return run function slf:dialog/say/horn_more
clear @s minecraft:paper[minecraft:item_model="slf:mud_digger_tooth"] 1
clear @s minecraft:paper[minecraft:item_model="slf:digger_hide"] 1
clear @s minecraft:iron_ingot 8
scoreboard players set @s slf.q.horn 2
scoreboard players add @s slf.exp 300
function slf:give/helm_battlehorn
playsound minecraft:block.anvil.use player @s ~ ~ ~ 0.6 1.1
function slf:dialog/say/horn_end
function slf:dialog/done/horn
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
