# As a player: does something holy keep curses off them? Returns 1 if so.
execute if score @s slf.holy matches 1.. run return 1
execute if entity @s[tag=slf.was_holy_knight] run return 1
execute if entity @s[tag=slf.was_paladin] run return 1
execute if entity @s[tag=slf.was_priest] run return 1
execute if entity @s[tag=slf.was_cleric] run return 1
return 0
