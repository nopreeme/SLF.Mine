# A charge ended by a wall: the horns ring, and it has to stop all the same.
playsound minecraft:entity.goat.ram_impact hostile @a ~ ~ ~ 2 0.5
particle minecraft:block{block_state:"minecraft:stone"} ^ ^1 ^1.4 0.4 0.4 0.4 0.1 30
scoreboard players set @s slf.sheep 37
function slf:mob/ground_sheep/stop
