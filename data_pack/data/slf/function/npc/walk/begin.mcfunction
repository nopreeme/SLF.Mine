# As a new walker, at itself, at the end of slf:walk here. (slf.npc_attention: npc/look leaves it alone, so it doesn't walk sideways past a player.)
tag @s add slf.walker
tag @s add slf.npc_attention
tag @s add slf.walk_on
scoreboard players set @s slf.walk 0
scoreboard players set @s slf.walk_wait 0
scoreboard players set @s slf.walk_held 0
function slf:npc/walk/go
