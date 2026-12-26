# Every second (mob/tick), and right after someone is placed. NPCs from before they had human bodies get one.
execute if entity @e[type=minecraft:villager,tag=slf.npc,limit=1] run function slf:npc/convert
# Every person has an invisible click area around them (a mannequin itself doesn't answer a right click); one left behind goes.
function slf:npc/rabbit/upkeep
execute as @e[tag=slf.npc_person,tag=!slf.npc_rabbit] at @s unless entity @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..0.3] run summon minecraft:interaction ~ ~ ~ {Tags:["slf.npc_touch"],width:0.9f,height:2.0f,response:1b}
execute as @e[type=minecraft:interaction,tag=slf.npc_touch] at @s unless entity @e[tag=slf.npc_person,distance=..0.3] run kill @s
