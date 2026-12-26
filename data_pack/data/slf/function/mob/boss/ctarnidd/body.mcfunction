# Gives Ctarnidd its visible body, at it: one part for each piece that moves (mob/rig/ctarnidd, made by tools/gen_mob_anim.py from
# tools/ref_models/ctarnidd.json). What is left of an earlier one goes first.
tag @s add slf.has_body
kill @e[tag=slf.ctarnidd_part]
function slf:mob/rig/ctarnidd/body
