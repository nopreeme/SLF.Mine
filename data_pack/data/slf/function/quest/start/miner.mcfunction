# Runs as a player accepting The Missing Miner: their own search site 60 blocks out - a torn bag, a broken pickaxe and
# Tomic's journal, half-buried. Picking up the journal (advancement slf:quest/journal) is the find.
scoreboard players set @s slf.q.miner 1
execute if data storage slf:world spot.miner run return run function slf:quest/miner/at_spot
scoreboard players operation #me slf.pid = @s slf.pid
execute store result storage slf:quest yaw int 1 run random value 0..359
function slf:quest/miner/place with storage slf:quest
function slf:dialog/say/miner_start
execute as @e[tag=slf.miner_site] if score @s slf.pid = #me slf.pid store result score #x slf.tmp run data get entity @s Pos[0]
execute as @e[tag=slf.miner_site] if score @s slf.pid = #me slf.pid store result score #z slf.tmp run data get entity @s Pos[2]
scoreboard players operation @s slf.note1 = #x slf.tmp
scoreboard players operation @s slf.note2 = #z slf.tmp
function slf:dialog/note/miner_site
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
