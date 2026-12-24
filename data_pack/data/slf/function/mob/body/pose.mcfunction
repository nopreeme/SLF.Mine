# Macro, runs as the body of a mob on two legs: shows one of its poses (models slf:<mob><pose>, tools/gen_mob_models.py).
$execute if entity @s[tag=slf.body_goblin] run data modify entity @s item.components."minecraft:item_model" set value "slf:goblin$(pose)"
$execute if entity @s[tag=slf.body_red_hat_goblin] run data modify entity @s item.components."minecraft:item_model" set value "slf:red_hat_goblin$(pose)"
$execute if entity @s[tag=slf.body_orc] run data modify entity @s item.components."minecraft:item_model" set value "slf:orc$(pose)"
