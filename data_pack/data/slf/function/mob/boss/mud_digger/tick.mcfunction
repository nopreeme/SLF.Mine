# Every tick while the Mud Digger's model exists (skills/tick): the model follows the hitbox. While dug in, the model sits
# almost fully underground (the dorsal fin cuts through the mud).
execute unless entity @e[tag=slf.mud_digger,limit=1] run return run kill @e[tag=slf.digger_part]
execute if entity @e[tag=slf.digger_part,tag=!slf.part2,limit=1] run function slf:mob/boss/mud_digger/rebuild
execute as @e[tag=slf.digger_part,limit=1] at @e[tag=slf.mud_digger,limit=1] run tp @s ~ ~ ~ ~ 0
execute if entity @e[tag=slf.mud_digger,tag=slf.dug,limit=1] as @e[tag=slf.digger_part,tag=!slf.low,limit=1] run function slf:mob/boss/mud_digger/sink
execute if entity @e[tag=slf.mud_digger,tag=!slf.dug,limit=1] as @e[tag=slf.digger_part,tag=slf.low,limit=1] run function slf:mob/boss/mud_digger/rise
execute as @e[tag=slf.mud_digger,limit=1] at @s run function slf:mob/boss/mud_digger/step
execute as @e[tag=slf.mud_digger,limit=1] at @s run function slf:mob/boss/bar {id:"mud_digger"}
