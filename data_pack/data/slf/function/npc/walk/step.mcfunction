# Every 2 ticks, as each walker near a player, at itself: one step of 0.2 blocks, with its click area. Small steps move its legs by themselves.
execute if score @s slf.walk_wait matches 1.. run return run function slf:npc/walk/wait
execute positioned ^ ^ ^0.9 if entity @e[type=minecraft:mannequin,distance=..0.6,limit=1] run return run function slf:npc/walk/held
execute positioned ^ ^ ^0.9 if entity @a[distance=..0.7,gamemode=!spectator,limit=1] run return run function slf:npc/walk/held
execute unless block ^ ^ ^0.6 #slf:walk_through run return run function slf:npc/walk/turn
execute as @e[type=minecraft:interaction,tag=slf.npc_touch,distance=..0.4,limit=1] run tp @s ^ ^ ^0.2
tp @s ^ ^ ^0.2
execute if entity @s[tag=slf.walk_off] at @s run return run function slf:npc/walk/off
scoreboard players remove @s slf.walk_left 1
execute if score @s slf.walk_left matches ..0 run function slf:npc/walk/arrive
