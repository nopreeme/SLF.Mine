scoreboard players set #price slf.tmp 80
execute unless function slf:shop/garren/pay run return 0
give @s minecraft:iron_chestplate[minecraft:item_name={text:"Basic Iron Chestplate",color:"white",italic:false}] 1
tellraw @s ["",{"text":" Bought Basic Iron Chestplate for ","color":"gray"},{"score":{"name":"#price","objective":"slf.tmp"},"color":"gray"},{"text":" Mahni. ","color":"gray"},{"score":{"name":"@s","objective":"slf.mahni"},"color":"yellow"},{"text":" left.","color":"gray"}]
