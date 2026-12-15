# Runs as a mob of mob/flash/check: turns the red look of its model on or off (item modifier slf:mob/<modifier>).
execute if score @s slf.hurt matches 1.. run tag @s add slf.flashing
execute if score @s slf.hurt matches 0 run tag @s remove slf.flashing
# Goblins, Redcap Goblins and orcs wear their head model.
$execute if items entity @s armor.head minecraft:paper run item modify entity @s armor.head slf:mob/$(modifier)
# Vorpal Bunnies and Mud Frogs: their body rides them (mob/body).
$execute on passengers if entity @s[tag=slf.mob_body] run item modify entity @s contents slf:mob/$(modifier)
# The Ravenous Snake and the Mud Digger: their parts follow them.
$execute if entity @s[tag=slf.snake] run item modify entity @e[tag=slf.snake_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.mud_digger] run item modify entity @e[tag=slf.digger_part] contents slf:mob/$(modifier)
