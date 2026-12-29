# Admin: the Ravenous Snake lives here from now on. Stand in the middle of the clearing before the bridge; then mark the bridge
# itself with lair/set_gate. While a lair is set the snake appears nowhere else (mob/boss/roll).
kill @e[type=minecraft:marker,tag=slf.snake_lair]
summon minecraft:marker ~ ~ ~ {Tags:["slf.snake_lair"]}
execute store result storage slf:world snake.x int 1 run data get entity @s Pos[0]
execute store result storage slf:world snake.y int 1 run data get entity @s Pos[1]
execute store result storage slf:world snake.z int 1 run data get entity @s Pos[2]
scoreboard players set #snake_rest slf.timer 0
tellraw @s {"text":"The Ravenous Snake lives here now. Mark the bridge it guards with /function slf:mob/boss/ravenous_snake/lair/set_gate.","color":"gold"}
