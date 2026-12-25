# Gives the snake its visible body, at it: the head on its reared-up neck (seg0, six moving parts), seven coils (seg1-seg7) and the tail
# with its seven petals (seg8). tick keeps them following each other, so the body slithers after the head. All made by tools/gen_mob_anim.py from
# tools/ref_models/ravenous_snake_*.json. What is left of an earlier one goes first.
kill @e[tag=slf.snake_part]
function slf:mob/rig/ravenous_snake_head/body
function slf:mob/rig/ravenous_snake_coils/body
function slf:mob/rig/ravenous_snake_tail/body
scoreboard players set @e[tag=slf.main_ravenous_snake_head] slf.hurt 0
