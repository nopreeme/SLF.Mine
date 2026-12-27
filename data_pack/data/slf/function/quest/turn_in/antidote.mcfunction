execute store result score #b slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:antidote_bundle"] 0
execute if score #b slf.tmp matches ..2 run return run function slf:dialog/say/antidote_more
clear @s minecraft:paper[minecraft:item_model="slf:antidote_bundle"] 3
scoreboard players set @s slf.q.antidote 2
scoreboard players add @s slf.exp 100
scoreboard players add @s slf.mahni 30
give @s minecraft:honey_bottle[minecraft:item_name={text:"Antidote",color:"green",italic:false},minecraft:lore=[{text:"Cures poison. Lysa makes them daily.",color:"gray",italic:true}]] 2
function slf:dialog/say/antidote_end
function slf:dialog/done/antidote
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
