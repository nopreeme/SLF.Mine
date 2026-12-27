execute store result score #skins slf.tmp run clear @s minecraft:book[minecraft:custom_model_data={strings:["slf.mud_frog_skin"]}] 0
execute if score #skins slf.tmp matches ..3 run return run function slf:dialog/say/splitblade_more
clear @s minecraft:book[minecraft:custom_model_data={strings:["slf.mud_frog_skin"]}] 4
scoreboard players set @s slf.q.splitblade 2
scoreboard players add @s slf.exp 250
scoreboard players add @s slf.mahni 50
function slf:give/mask_splitblade
function slf:give/chest_splitblade
function slf:give/pants_splitblade
function slf:give/boots_splitblade
function slf:dialog/say/splitblade_end
function slf:dialog/done/splitblade
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
