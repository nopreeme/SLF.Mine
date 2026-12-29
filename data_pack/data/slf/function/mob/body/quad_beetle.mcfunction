# Runs as a Quad Beetle, at it: gives it its visible body. The hoglin itself becomes an invisible hitbox and eight item
# displays ride on it, one for each part that moves (mob/rig/quad_beetle, tools/gen_mob_anim.py). Without its shell it has six.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
function slf:mob/rig/quad_beetle/body
function slf:mob/body/name
