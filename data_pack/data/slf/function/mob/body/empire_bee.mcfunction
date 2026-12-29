# Runs as an Empire Bee Worker or Hunter, at it: gives it its visible body. The bee itself becomes an invisible hitbox, and one item display for each
# part that moves rides on it (mob/rig, tools/gen_mob_anim.py). It still buzzes.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
execute if entity @s[tag=slf.empire_bee_worker] run function slf:mob/rig/empire_bee_worker/body
execute if entity @s[tag=slf.empire_bee_hunter] run function slf:mob/rig/empire_bee/body
function slf:mob/body/name
