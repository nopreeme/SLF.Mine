# (npc/look) The way it faced before is kept in slf.npc_yaw, in tenths of a degree.
execute unless score @s slf.npc_yaw matches -99999.. store result score @s slf.npc_yaw run data get entity @s Rotation[0] 10
tag @s add slf.looking
execute if entity @s[tag=slf.npc_rabbit] run return run function slf:npc/rabbit/look_at
execute anchored eyes run rotate @s facing entity @p[distance=..6,gamemode=!spectator] eyes
