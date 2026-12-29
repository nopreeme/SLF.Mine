# At a mob in a cave: may a beetle come here? Returns 1 if there is room for one and none is near.
execute if entity @e[tag=slf.quad_beetle,distance=..24] run return 0
return run function slf:mob/room
