# As the body's main bone, at it, when the Mud Digger hits the ground head first. In Phase 2 the whole marsh quakes.
particle minecraft:block{block_state:"minecraft:mud"} ~ ~0.5 ~ 1.5 0.5 1.5 0.2 80
playsound minecraft:block.mud.break hostile @a[distance=..32] ~ ~ ~ 2 0.5
playsound minecraft:entity.generic.explode hostile @a[distance=..32] ~ ~ ~ 0.7 0.6
execute positioned ^ ^ ^0.8 run function slf:fx/digger_slam
execute as @e[tag=slf.mud_digger,tag=slf.phase2,limit=1] run function slf:mob/boss/mud_digger/quake
