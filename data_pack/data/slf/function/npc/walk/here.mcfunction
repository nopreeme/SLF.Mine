# The walker's own leg, to slf:walk here
execute store result storage slf:walk at.leg int 1 run scoreboard players get @s slf.walk
function slf:npc/walk/pick with storage slf:walk at
