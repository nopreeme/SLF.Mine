# Runs as a mob of mob/flash/check: turns the red look of its model on or off (item modifier slf:mob/<modifier>).
execute if score @s slf.hurt matches 1.. run tag @s add slf.flashing
execute if score @s slf.hurt matches 0 run tag @s remove slf.flashing
# Goblins, Redcap Goblins, orcs, Vorpal Bunnies and Mud Frogs: their body rides them (mob/body).
$execute on passengers if entity @s[tag=slf.mob_body] run item modify entity @s contents slf:mob/$(modifier)
$execute on passengers if entity @s[tag=slf.mob_bone] run item modify entity @s contents slf:mob/$(modifier)
# The bosses: their parts follow them.
$execute if entity @s[tag=slf.snake] run item modify entity @e[tag=slf.snake_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.mud_digger] run item modify entity @e[tag=slf.digger_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.humming_lich] run item modify entity @e[tag=slf.lich_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.boss_lycagon] run item modify entity @e[tag=slf.lycagon_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.boss_wethermon] run item modify entity @e[tag=slf.wethermon_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.boss_ctarnidd] run item modify entity @e[tag=slf.ctarnidd_part] contents slf:mob/$(modifier)
$execute if entity @s[tag=slf.boss_siegwurm] run item modify entity @e[tag=slf.siegwurm_part] contents slf:mob/$(modifier)
