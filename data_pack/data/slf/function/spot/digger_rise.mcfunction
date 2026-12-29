function slf:mob/boss/mud_digger/spawn
tag @e[tag=slf.boss_new,tag=slf.mud_digger] add slf.spot_beast
tag @e[tag=slf.boss_new] remove slf.boss_new
particle minecraft:block{block_state:"minecraft:mud"} ~ ~0.5 ~ 2 0.6 2 0.2 160
playsound minecraft:entity.wither.spawn hostile @a[distance=..72] ~ ~ ~ 0.6 0.6
tellraw @a[distance=..72] ["",{"text":"⚠ ","color":"red"},{"text":"The Mud Digger bursts out of the marsh!","color":"red","bold":true}]
