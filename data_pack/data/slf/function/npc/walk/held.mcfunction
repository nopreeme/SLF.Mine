# (npc/walk/step) Somebody is in the way. After a moment it goes round them, on the right, or if there is no room (and after 2 seconds) on the left.
# With no room at all for 8 seconds it turns round.
scoreboard players add @s slf.walk_held 1
execute if score @s slf.walk_held matches ..4 run return 0
execute if score @s slf.walk_held matches 80.. run return run function slf:npc/walk/turn
execute positioned ^-0.9 ^ ^0.2 if function slf:npc/walk/room run return run function slf:npc/walk/aside {x:"-0.16"}
execute if score @s slf.walk_held matches 20.. positioned ^0.9 ^ ^0.2 if function slf:npc/walk/room run function slf:npc/walk/aside {x:"0.16"}
