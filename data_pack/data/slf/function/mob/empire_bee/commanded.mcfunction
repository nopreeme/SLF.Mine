# As an Empire Bee at its Queen's command, at it: it hunts now, faster and for 6 seconds harder, and goes for the prey at once.
tag @s remove slf.eb_lost
tag @s add slf.eb_swarm
attribute @s minecraft:flying_speed base set 0.95
effect give @s minecraft:strength 6 0
scoreboard players set @s slf.bee 1
