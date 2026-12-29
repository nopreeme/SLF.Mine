# Admin: the snake leaves its lair and appears at random in forests again. Run it near the lair: markers in unloaded chunks stay.
kill @e[type=minecraft:marker,tag=slf.snake_lair]
kill @e[type=minecraft:marker,tag=slf.snake_gate]
data remove storage slf:world snake
tellraw @s {"text":"The Ravenous Snake has no lair any more.","color":"gray"}
