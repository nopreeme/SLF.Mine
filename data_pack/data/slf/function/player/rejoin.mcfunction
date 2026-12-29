# Runs when a player comes back (slf.leave counts minecraft.custom:leave_game).
scoreboard players set @s slf.leave 0
execute if entity @s[tag=slf.choosing] run return run scoreboard players set @s slf.start_t 1
execute unless entity @s[tag=slf.class_chosen] run function slf:class/select
