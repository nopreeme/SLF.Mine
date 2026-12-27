scoreboard players set #price slf.tmp 70
execute unless function slf:shop/garren/pay run return 0
give @s minecraft:iron_leggings[minecraft:item_name={text:"Basic Iron Leggings",color:"white",italic:false}] 1
tellraw @s ["",{"text":" Bought Basic Iron Leggings for ","color":"gray"},{"score":{"name":"#price","objective":"slf.tmp"},"color":"gray"},{"text":" Mahni. ","color":"gray"},{"score":{"name":"@s","objective":"slf.mahni"},"color":"yellow"},{"text":" left.","color":"gray"}]
