# Runs as the Humming Lich every second (mob/tick). Between blows, in turn:
#   the Grudge   rings under every player and in three places around it; miasma bursts out of them. Keep moving.
#   its Song     two seconds of humming in a ring of 7 blocks; whoever is still inside is hurt and cursed. Its other bodies sing along.
# At half its health it splits: six more bodies, each with its own weapon. They share its health: hurting any of them hurts it.
data modify entity @s InWaterTime set value 0
execute unless entity @a[gamemode=!creative,gamemode=!spectator,distance=..32] run return 0
function slf:mob/boss/humming_lich/hum
execute if score @e[tag=slf.main_humming_lich,limit=1] slf.pose matches 3..5 run return 0
execute unless entity @s[tag=slf.phase2] store result score #hp slf.tmp run data get entity @s Health
execute unless entity @s[tag=slf.phase2] if score #hp slf.tmp matches ..300 run return run function slf:mob/boss/humming_lich/split
scoreboard players remove @s slf.timer 1
execute if score @s slf.timer matches 1.. run return 0
scoreboard players set @s slf.timer 5
execute if entity @s[tag=slf.phase2] run scoreboard players set @s slf.timer 4
scoreboard players add @s slf.frame 1
execute if score @s slf.frame matches 2.. run scoreboard players set @s slf.frame 0
execute if score @s slf.frame matches 0 if entity @a[gamemode=!creative,gamemode=!spectator,distance=..14] run return run function slf:mob/boss/humming_lich/play {pose:4}
function slf:mob/boss/humming_lich/play {pose:3}
