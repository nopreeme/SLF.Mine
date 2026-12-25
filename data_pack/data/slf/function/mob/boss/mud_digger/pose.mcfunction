# Macro: shows one of the Mud Digger's poses (models slf:mud_digger<pose>, tools/gen_mob_models.py).
$data modify entity @e[tag=slf.digger_part,limit=1] item.components."minecraft:item_model" set value "slf:mud_digger$(pose)"
