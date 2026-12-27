scoreboard players set #price slf.tmp 50
execute unless function slf:shop/garren/pay run return 0
give @s minecraft:iron_helmet[minecraft:item_name={text:"Basic Iron Helmet",color:"white",italic:false}] 1
tellraw @s ["",{"text":" Bought Basic Iron Helmet for ","color":"gray"},{"score":{"name":"#price","objective":"slf.tmp"},"color":"gray"},{"text":" Mahni. ","color":"gray"},{"score":{"name":"@s","objective":"slf.mahni"},"color":"yellow"},{"text":" left.","color":"gray"}]
