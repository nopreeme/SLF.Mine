# As a player: out of the other door, two blocks before it (so that nobody is taken straight back), looking away from it.
$execute in minecraft:overworld positioned $(x) $(y) $(z) rotated $(yaw) 0 run tp @s ^ ^ ^2 ~ ~
execute at @s run playsound minecraft:block.amethyst_block.chime player @a[distance=..12] ~ ~ ~ 1 0.7
execute at @s run playsound minecraft:item.chorus_fruit.teleport player @a[distance=..12] ~ ~ ~ 0.5 1.4
