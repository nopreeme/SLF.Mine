# Runs as the Mud Digger the first time its health drops below 20% (80 of 400): it roars, and dives a second later.
tag @s add slf.phase2
tellraw @a[gamemode=!creative,gamemode=!spectator,distance=..32] {"text":"The Mud Digger goes berserk and sinks into the marsh!","color":"dark_green","bold":true}
scoreboard players set @s slf.timer 6
scoreboard players set @e[tag=slf.main_mud_digger] slf.pose 6
scoreboard players set @e[tag=slf.main_mud_digger] slf.frame 0
playsound minecraft:entity.ravager.roar hostile @a[distance=..32] ~ ~ ~ 2 0.5
