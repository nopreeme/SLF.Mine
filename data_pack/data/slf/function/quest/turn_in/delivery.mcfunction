clear @s minecraft:paper[minecraft:item_model="slf:beef_package"] 1
scoreboard players set @s slf.q.delivery 2
scoreboard players add @s slf.exp 250
scoreboard players add @s slf.mahni 50
give @s minecraft:chainmail_chestplate[minecraft:item_name={text:"Basic Armor Piece",color:"white",italic:false}] 1
tag @s add slf.garren_customer
function slf:dialog/say/delivery_end_1
function slf:dialog/say/delivery_end_2
function slf:dialog/done/delivery
function slf:dialog/done/beef
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
