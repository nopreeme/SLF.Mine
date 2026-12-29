# Gives the Humming Lich its visible body, at it: seven parts (mob/rig/humming_lich, made by tools/gen_mob_anim.py).
# What is left of an earlier one goes first.
kill @e[tag=slf.lich_part]
kill @e[tag=slf.lich_shade]
scoreboard players set #pain slf.hp_was 0
function slf:mob/rig/humming_lich/body
