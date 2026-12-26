# Gives Wethermon its visible body, at it: one part for each piece that moves (mob/rig/wethermon, made by tools/gen_mob_anim.py from
# tools/ref_models/wethermon.json). What is left of an earlier one goes first.
tag @s add slf.has_body
kill @e[tag=slf.wethermon_part]
function slf:mob/rig/wethermon/body
