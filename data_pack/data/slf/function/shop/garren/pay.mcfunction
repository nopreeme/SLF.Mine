# Takes #price slf.tmp (less the player's discount) for something of Garren's. Returns 1 if it was paid.
# His shop is for customers (Brother's Beef or Fellow Survivor), and only while standing at it.
execute unless entity @s[tag=slf.garren_customer] run return 0
execute at @s unless entity @e[tag=slf.npc.garren,distance=..8] run tellraw @s {"text":" You are too far from Garren's shop.","color":"gray"}
execute at @s unless entity @e[tag=slf.npc.garren,distance=..8] run return 0
function slf:shop/garren/discount
execute if score @s slf.mahni < #price slf.tmp run tellraw @s ["",{"text":"[Garren] ","color":"gold"},{"text":"That's ","color":"white"},{"score":{"name":"#price","objective":"slf.tmp"},"color":"white"},{"text":" Mahni. You have ","color":"white"},{"score":{"name":"@s","objective":"slf.mahni"},"color":"yellow"},{"text":".","color":"white"}]
execute if score @s slf.mahni < #price slf.tmp run return 0
scoreboard players operation @s slf.mahni -= #price slf.tmp
playsound minecraft:entity.villager.yes neutral @s ~ ~ ~ 0.6 1
return 1
