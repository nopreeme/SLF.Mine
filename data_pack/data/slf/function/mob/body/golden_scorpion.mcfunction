# Runs as a Golden Scorpion, at it: gives it its visible body. The hoglin itself becomes an invisible hitbox and seven item
# displays ride on it, one for each part that moves (mob/rig/golden_scorpion, tools/gen_mob_anim.py). The moonlight in it glows.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
function slf:mob/rig/golden_scorpion/body
execute on passengers run data merge entity @s {brightness:{sky:15,block:11}}
function slf:mob/body/name
