# Every tick as the Mud Digger while it is after its target: 0.8 blocks closer, until it is 2 blocks away (in Phase 2, right underneath).
execute if entity @s[tag=!slf.phase2] facing entity @a[tag=slf.digger_target,limit=1] feet unless entity @a[tag=slf.digger_target,distance=..2.4] run tp @s ^ ^ ^0.8 ~ 0
execute if entity @s[tag=slf.phase2] facing entity @a[tag=slf.digger_target,limit=1] feet unless entity @a[tag=slf.digger_target,distance=..0.8] run tp @s ^ ^ ^0.8 ~ 0
particle minecraft:block{block_state:"minecraft:mud"} ~ ~0.2 ~ 0.7 0.1 0.7 0.1 8
playsound minecraft:block.mud.step hostile @a[distance=..24] ~ ~ ~ 1 0.5
