# As a zombie of the canyon, at it (mob/zombie_seen): General Dullahan comes in its place, unless there is one already.
execute if entity @e[tag=slf.general_dullahan,distance=..128] run return 0
execute unless function slf:mob/room run return 0
function slf:mob/general_dullahan/spawn
tp @s ~ -400 ~
kill @s
