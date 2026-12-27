# Garren mends the armour the player wears.
function slf:shop/garren/repair_price
execute if score #price slf.tmp matches 0 run return run tellraw @s ["",{"text":"[Garren] ","color":"gold"},{"text":"Not a scratch on it. Come back when there's work to do.","color":"white"}]
execute unless function slf:shop/garren/pay run return 0
execute if score #head slf.tmp matches 1.. run item modify entity @s armor.head {function:"minecraft:set_damage",damage:1.0}
execute if score #chest slf.tmp matches 1.. run item modify entity @s armor.chest {function:"minecraft:set_damage",damage:1.0}
execute if score #legs slf.tmp matches 1.. run item modify entity @s armor.legs {function:"minecraft:set_damage",damage:1.0}
execute if score #feet slf.tmp matches 1.. run item modify entity @s armor.feet {function:"minecraft:set_damage",damage:1.0}
playsound minecraft:block.smithing_table.use neutral @s ~ ~ ~ 0.8 1
tellraw @s ["",{"text":" Armour repaired for ","color":"gray"},{"score":{"name":"#price","objective":"slf.tmp"},"color":"gray"},{"text":" Mahni. ","color":"gray"},{"score":{"name":"@s","objective":"slf.mahni"},"color":"yellow"},{"text":" left.","color":"gray"}]
