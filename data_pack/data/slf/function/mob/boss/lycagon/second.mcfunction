# Runs as Lycagon every second (mob/tick), only while players are near. Between bites it has two special attacks, in turn:
#   Shadow: it melts into its own shadow (it can't be hurt), the shadow comes after its target, a ring shows for a second where it will
#           leap out. Below 40% health its shadow splits: rings appear under everyone near, and claws come out of those too.
#   Howl:   a wide ring for a second and a half; whoever is still in it can't move for 2 seconds. Only if someone is that close.
execute unless entity @a[gamemode=!creative,gamemode=!spectator,distance=..32] run return 0
execute if entity @s[tag=slf.sunk] run return 0
execute if score @e[tag=slf.main_lycagon,limit=1] slf.pose matches 3..6 run return 0
execute unless entity @s[tag=slf.phase2] store result score #hp slf.tmp run data get entity @s Health
execute unless entity @s[tag=slf.phase2] if score #hp slf.tmp matches ..184 run function slf:mob/boss/lycagon/phase2
scoreboard players remove @s slf.timer 1
execute if score @s slf.timer matches 1.. run return 0
scoreboard players set @s slf.timer 4
execute if score @s slf.frame matches 1 run scoreboard players set @s slf.timer 5
execute if score @s slf.frame matches 1 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..7] run return run function slf:mob/boss/lycagon/howl
function slf:mob/boss/lycagon/sink
