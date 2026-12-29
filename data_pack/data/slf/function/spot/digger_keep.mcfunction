# It is out, at the canyon's middle: its rest counts from the moment it is gone. Outside the canyon it is put back; when everyone has left, it leaves too.
scoreboard players set #digger_rest slf.timer 900
execute as @e[tag=slf.spot_beast,tag=!slf.hunting,limit=1] unless entity @s[distance=..46] run tp @s ~ ~ ~
execute if entity @a[gamemode=!creative,gamemode=!spectator,distance=..64] run return 1
kill @e[tag=slf.digger_part]
data modify entity @e[tag=slf.spot_beast,limit=1] DeathLootTable set value "minecraft:empty"
tag @e[tag=slf.spot_beast] remove slf.mob
kill @e[tag=slf.spot_beast]
scoreboard players set #digger_rest slf.timer 0
