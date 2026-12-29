# As a zombie on the cliff at night, at it (mob/zombie_seen): a Golden Scorpion comes in its place, unless there is one already.
execute if entity @e[type=minecraft:hoglin,tag=slf.golden_scorpion,distance=..128] run return 0
execute unless function slf:mob/room run return 0
function slf:mob/golden_scorpion/spawn
tp @s ~ -400 ~
kill @s
