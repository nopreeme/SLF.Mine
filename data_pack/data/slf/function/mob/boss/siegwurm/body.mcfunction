# Gives Siegwurm its visible body, at it: one part for each piece that moves (mob/rig/siegwurm, made by tools/gen_mob_anim.py from
# tools/ref_models/siegwurm.json). What is left of an earlier one goes first.
tag @s add slf.has_body
kill @e[tag=slf.siegwurm_part]
function slf:mob/rig/siegwurm/body
