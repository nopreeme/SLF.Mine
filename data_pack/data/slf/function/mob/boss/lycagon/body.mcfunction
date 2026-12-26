# Gives Lycagon its visible body, at it: one part for each piece that moves (mob/rig/lycagon, made by tools/gen_mob_anim.py from
# tools/ref_models/lycagon.json). What is left of an earlier one goes first.
tag @s add slf.has_body
kill @e[tag=slf.lycagon_part]
function slf:mob/rig/lycagon/body
