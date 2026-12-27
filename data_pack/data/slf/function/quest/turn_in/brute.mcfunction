scoreboard players set @s slf.q.brute 2
scoreboard players add @s slf.exp 150
scoreboard players add @s slf.mahni 40
give @s minecraft:leather_chestplate[minecraft:item_name={text:"Beginner Leather Chestplate",color:"white",italic:false}] 1
function slf:dialog/say/brute_end
function slf:dialog/done/brute
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
