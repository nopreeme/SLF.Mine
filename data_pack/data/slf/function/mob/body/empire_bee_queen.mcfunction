# Runs as an Empire Bee Queen, at it: gives it its visible body. The bee itself becomes an invisible hitbox, and one item display for each
# part that moves rides on it (mob/rig, tools/gen_mob_anim.py). It still buzzes.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
function slf:mob/rig/empire_bee_queen/body
function slf:mob/body/name
