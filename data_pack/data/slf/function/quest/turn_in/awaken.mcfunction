# Runs as a player on step 2 talking to the Elder: hand in 5 Wild Herbs if they have them.
execute store result score #herbs slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:wild_herb"] 0
execute if score #herbs slf.tmp matches ..4 run return run function slf:dialog/say/awaken_more
clear @s minecraft:paper[minecraft:item_model="slf:wild_herb"] 5
scoreboard players set @s slf.q.awaken 3
scoreboard players add @s slf.exp 50
give @s minecraft:potion[minecraft:potion_contents={potion:"minecraft:healing"},minecraft:item_name={text:"Basic Health Potion",color:"red",italic:false}] 3
function slf:dialog/say/awaken_end
function slf:dialog/done/awaken
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
