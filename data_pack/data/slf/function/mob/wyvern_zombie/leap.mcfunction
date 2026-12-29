# As a Wyvern Zombie in the air, at it: 0.9 blocks a tick towards its landing spot (the body's arc is in its animation),
# and 2.6 short of it: its head comes down on the spot. A wall stops it.
function slf:mob/wyvern_zombie/mine
execute facing entity @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] feet run rotate @s ~ 0
execute if entity @e[type=minecraft:marker,tag=slf.wz_mine,distance=..2.6] run return 0
execute facing entity @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] feet positioned ^ ^ ^0.9 unless block ~ ~1.1 ~ #minecraft:replaceable run return 0
execute facing entity @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] feet positioned ^ ^ ^0.9 unless block ~ ~0.2 ~ #minecraft:replaceable run return run tp @s ~ ~1 ~
execute facing entity @e[type=minecraft:marker,tag=slf.wz_mine,limit=1] feet run tp @s ^ ^ ^0.9
