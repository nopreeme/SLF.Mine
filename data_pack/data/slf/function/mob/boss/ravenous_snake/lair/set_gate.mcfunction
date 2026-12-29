# Admin: stand where the bridge begins and look across. Nobody gets onto it before they have beaten the snake.
kill @e[type=minecraft:marker,tag=slf.snake_gate]
summon minecraft:marker ~ ~ ~ {Tags:["slf.snake_gate","slf.gate_new"]}
execute as @e[type=minecraft:marker,tag=slf.gate_new] run tp @s ~ ~ ~ ~ 0
tag @e[tag=slf.gate_new] remove slf.gate_new
tellraw @s {"text":"The Ravenous Snake guards this bridge now.","color":"gold"}
