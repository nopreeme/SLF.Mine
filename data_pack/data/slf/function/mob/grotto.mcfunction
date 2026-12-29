# Runs once per wild monster that the Prismatic Forest Grotto gives away for its own (mob/hoglin_seen, zombie_seen), at it:
# 1 in 2 a Quad Beetle, otherwise, or if there is no room for a beetle, a swarm of Empire Bees. The monster itself always goes.
execute store result score #roll slf.tmp run random value 1..2
execute if score #grotto slf.tmp matches 1.. run scoreboard players operation #roll slf.tmp = #grotto slf.tmp
scoreboard players set #room slf.tmp 0
execute if score #roll slf.tmp matches 1 store result score #room slf.tmp run function slf:mob/quad_beetle/room
execute if score #room slf.tmp matches 1 run function slf:mob/quad_beetle/spawn
execute if score #room slf.tmp matches 0 run function slf:mob/empire_bee/swarm
tp @s ~ -400 ~
kill @s
