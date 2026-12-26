# (npc/look) Nobody near: back to the way it stood. The score goes too, so someone who is moved keeps the new way.
execute store result entity @s Rotation[0] float 0.1 run scoreboard players get @s slf.npc_yaw
data modify entity @s Rotation[1] set value 0f
scoreboard players reset @s slf.npc_yaw
tag @s remove slf.looking
execute if entity @s[tag=slf.npc_rabbit] run function slf:npc/rabbit/look_away
