# Admin: from now on only invited players get into Rabituza: those with the tag slf.rabituza_guest (/tag <player> add slf.rabituza_guest).
data modify storage slf:world magic_door_locked set value 1b
tellraw @s {"text":"The magic door is for invited guests only.","color":"gold"}
