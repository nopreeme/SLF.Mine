# Runs as a player accepting the Ravenous Snake quest: it waits in its lair at the bridge, or, in a world without one, 50 blocks
# out (unless one is already about).
scoreboard players set @s slf.q.guardian 1
scoreboard players set @s slf.q.snake 0
execute if data storage slf:world snake run return run function slf:quest/guardian/at_bridge
execute unless entity @e[tag=slf.snake] store result storage slf:quest yaw int 1 run random value 0..359
execute unless entity @e[tag=slf.snake] run function slf:quest/guardian/place with storage slf:quest
tag @e[tag=slf.boss_new] remove slf.boss_new
function slf:dialog/say/guardian_start
execute as @e[tag=slf.snake,limit=1] store result score #x slf.tmp run data get entity @s Pos[0]
execute as @e[tag=slf.snake,limit=1] store result score #z slf.tmp run data get entity @s Pos[2]
scoreboard players operation @s slf.note1 = #x slf.tmp
scoreboard players operation @s slf.note2 = #z slf.tmp
function slf:dialog/note/guardian_place
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
