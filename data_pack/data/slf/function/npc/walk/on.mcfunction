# From the end of slf:walk here to another leg; at a spot it stands a while first.
scoreboard players set @s slf.walk_held 0
execute unless data storage slf:walk here.look run return run function slf:npc/walk/go
tag @s add slf.walk_spot
execute store result score @s slf.walk_wait run random value 30..100
function slf:npc/walk/face with storage slf:walk here
