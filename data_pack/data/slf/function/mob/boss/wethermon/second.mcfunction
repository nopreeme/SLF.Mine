# Runs as Wethermon every second (mob/tick), only while players are near. Between cuts he uses his techniques from the series, in turn:
#   Wind Slash   a lane 11 blocks long lights up, then a crescent of wind runs down it. Step aside.
#   Nimbus Fist  the half circle before him lights up, then a hand of cloud razes it. Get behind him, or out. (Nobody that close: Wind Slash.)
#   Thunderclap  he raises the blade; four times lightning strikes where each player stands, and around him. Keep moving.
# Below 30% health he wakes up (Clear Sky Conquest): a shock wave, and then hardly a pause between techniques.
execute unless entity @a[gamemode=!creative,gamemode=!spectator,distance=..32] run return 0
execute if score @e[tag=slf.main_wethermon,limit=1] slf.pose matches 3..6 run return 0
execute unless entity @s[tag=slf.phase2] store result score #hp slf.tmp run data get entity @s Health
execute unless entity @s[tag=slf.phase2] if score #hp slf.tmp matches ..150 run return run function slf:mob/boss/wethermon/awaken
scoreboard players remove @s slf.timer 1
execute if score @s slf.timer matches 1.. run return 0
scoreboard players set @s slf.timer 4
execute if entity @s[tag=slf.phase2] run scoreboard players set @s slf.timer 1
execute at @s facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..32] feet run rotate @s ~ 0
data modify entity @s NoAI set value 1b
scoreboard players add @s slf.frame 1
execute if score @s slf.frame matches 3.. run scoreboard players set @s slf.frame 0
execute if score @s slf.frame matches 0 run return run function slf:mob/boss/wethermon/thunder
execute if score @s slf.frame matches 2 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..7] run return run function slf:mob/boss/wethermon/fist
function slf:mob/boss/wethermon/slash
