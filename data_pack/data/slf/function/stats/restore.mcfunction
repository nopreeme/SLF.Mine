# As a player who is alive again after dying: HP and STR are applied anew this second, the shield starts from nothing.
tag @s remove slf.stats_lost
scoreboard players reset @s slf.hp_applied
scoreboard players reset @s slf.str_was
scoreboard players set @s slf.shield 0
