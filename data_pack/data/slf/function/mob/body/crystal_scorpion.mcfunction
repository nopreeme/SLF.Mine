# Runs as a Crystal Scorpion, at it: gives it its visible body. The hoglin itself becomes an invisible hitbox and seven item
# displays ride on it, one for each part that moves (mob/rig/crystal_scorpion, tools/gen_mob_anim.py).
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
function slf:mob/rig/crystal_scorpion/body
function slf:mob/body/name
