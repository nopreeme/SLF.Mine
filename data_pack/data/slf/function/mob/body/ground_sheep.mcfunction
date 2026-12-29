# Runs as a Ground Sheep, at it: gives it its visible body. The hoglin itself becomes an invisible hitbox and seven item
# displays ride on it, one for each part that moves (mob/rig/ground_sheep, tools/gen_mob_anim.py).
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
function slf:mob/rig/ground_sheep/body
function slf:mob/body/name
