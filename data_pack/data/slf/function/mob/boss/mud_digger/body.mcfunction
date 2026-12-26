# Gives the Mud Digger its visible body, at it: eight parts, one for each piece that moves (mob/rig/mud_digger, made by
# tools/gen_mob_anim.py from tools/ref_models/mud_digger.json). It sits 1.3 blocks back, so that its head is where it can be
# hit and not in the player's face. What is left of an earlier one goes first.
kill @e[tag=slf.digger_part]
function slf:mob/rig/mud_digger/body
