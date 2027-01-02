# (npc/walk/step) Standing still: at a spot, before turning round, or because a player talks to it.
execute if entity @s[tag=slf.walk_talk] run function slf:npc/walk/talking
scoreboard players remove @s slf.walk_wait 1
execute if score @s slf.walk_wait matches 1.. run return 0
execute if entity @s[tag=slf.looking] run function slf:npc/look_away
tag @s remove slf.walk_talk
execute unless entity @s[tag=slf.walk_spot] run return 0
tag @s remove slf.walk_spot
function slf:npc/walk/here
function slf:npc/walk/go
