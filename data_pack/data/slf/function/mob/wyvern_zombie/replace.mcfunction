# As a zombie of the canyon, at it (mob/zombie_seen): a Wyvern Zombie comes in its place, if there is room for it.
execute unless function slf:mob/room run return 0
function slf:mob/wyvern_zombie/spawn
tp @s ~ -400 ~
kill @s
