execute store result score #ore slf.tmp run clear @s minecraft:raw_iron 0
execute if score #ore slf.tmp matches ..4 run return run function slf:dialog/say/pickaxe_more
clear @s minecraft:raw_iron 5
scoreboard players set @s slf.q.pickaxe 2
scoreboard players add @s slf.exp 200
scoreboard players add @s slf.mahni 75
tag @s add slf.diremarsh_unlocked
give @s minecraft:iron_chestplate[minecraft:item_name={text:"Basic Iron Chestplate",color:"white",italic:false}] 1
function slf:dialog/say/pickaxe_end
function slf:dialog/done/pickaxe
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
