# The Mud Digger waits 60 blocks out (unless it is already about).
scoreboard players set @s slf.q.thirdrema 1
execute if data storage slf:world spot.digger run return run function slf:quest/thirdrema/at_spot
execute unless entity @e[tag=slf.mud_digger] store result storage slf:quest yaw int 1 run random value 0..359
execute unless entity @e[tag=slf.mud_digger] run function slf:quest/thirdrema/place with storage slf:quest
tag @e[tag=slf.boss_new] remove slf.boss_new
function slf:dialog/say/thirdrema_start
execute as @e[tag=slf.mud_digger,limit=1] store result score #x slf.tmp run data get entity @s Pos[0]
execute as @e[tag=slf.mud_digger,limit=1] store result score #z slf.tmp run data get entity @s Pos[2]
scoreboard players operation @s slf.note1 = #x slf.tmp
scoreboard players operation @s slf.note2 = #z slf.tmp
function slf:dialog/note/thirdrema_place
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
