# Runs when a player comes back (slf.leave counts minecraft.custom:leave_game).
scoreboard players set @s slf.leave 0
# (the game brings a returning player's boss bars back in any order: slf:guide/bars puts the pills under the compass again)
scoreboard players reset @s slf.g_bars
execute if entity @s[tag=slf.choosing] run return run scoreboard players set @s slf.start_t 1
execute unless entity @s[tag=slf.class_chosen] run function slf:class/select
