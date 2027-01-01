# A charge ended by a wall.
playsound minecraft:block.anvil.land hostile @a ~ ~ ~ 1 0.6
particle minecraft:block{block_state:"minecraft:stone"} ^ ^1 ^1.4 0.4 0.4 0.4 0.1 30
function slf:vfx/dual_impact
scoreboard players set @s slf.ride 53
function slf:mob/general_dullahan/stop
