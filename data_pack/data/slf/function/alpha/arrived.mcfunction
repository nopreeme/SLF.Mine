# As a player with a class who comes to Thirdrema for the first time in the alpha world, at them.
tag @s add slf.alpha_done
title @s times 10 90 30
title @s subtitle {"text":"You reached Thirdrema","color":"#DCF6FF"}
title @s title {"text":"Alpha 1 complete","color":"gold","bold":true}
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 1 1
summon minecraft:firework_rocket ~ ~2 ~ {LifeTime:20,FireworksItem:{id:"minecraft:firework_rocket",count:1,components:{"minecraft:fireworks":{explosions:[{shape:"large_ball",colors:[I;16766720,14481151],has_trail:1b}]}}}}
tellraw @s ["",{"text":"\n★ Alpha 1 complete ★\n","color":"gold","bold":true},{"text":"You made it from Firstia to Thirdrema at level ","color":"yellow"},{"score":{"name":"@s","objective":"slf.level"},"color":"white"},{"text":".\n","color":"yellow"},{"text":"Look around the town as long as you like. The lands behind its other gates come later.\n","color":"gray"}]
tellraw @a[distance=0.01..] ["",{"selector":"@s","color":"white"},{"text":" has reached Thirdrema!","color":"gold"}]
