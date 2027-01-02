# (npc/walk/step) Off its line, so its steps aren't counted: is it at the end of the leg yet? If somebody stands right there, near is enough.
function slf:npc/walk/here
execute if function slf:npc/walk/is_there run return run function slf:npc/walk/back_on
execute if score @s slf.walk_held matches 1.. if function slf:npc/walk/is_near run return run function slf:npc/walk/on
function slf:npc/walk/towards with storage slf:walk here
