tag @s add slf.origin_chosen
tag @s add slf.citizen
tellraw @s {"text":"You are an Average Joe of Firstia. Talk to its people: the Town Elder, the Guard Captain, the Distressed Farmer.","color":"green"}
execute if entity @s[tag=slf.choosing] run function slf:start/page
