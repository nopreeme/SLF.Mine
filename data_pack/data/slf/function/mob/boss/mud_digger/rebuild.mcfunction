# A Mud Digger summoned before the pack's new model: throw its old body away and give it the new one.
kill @e[tag=slf.digger_part]
execute as @e[tag=slf.mud_digger,limit=1] at @s run function slf:mob/boss/mud_digger/body
