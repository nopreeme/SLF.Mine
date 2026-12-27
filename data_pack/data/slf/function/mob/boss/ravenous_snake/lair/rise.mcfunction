# At the lair: someone has come into the clearing.
function slf:mob/boss/ravenous_snake/spawn
tag @e[tag=slf.boss_new,tag=slf.snake] add slf.lair_snake
tag @e[tag=slf.boss_new] remove slf.boss_new
particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.3 ~ 1.5 0.3 1.5 0.1 80
playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 0.6 0.7
tellraw @a[distance=..64] ["",{"text":"⚠ ","color":"red"},{"text":"The Ravenous Snake guards the bridge!","color":"red","bold":true}]
