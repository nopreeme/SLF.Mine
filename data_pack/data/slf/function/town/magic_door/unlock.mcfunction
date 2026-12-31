# Admin: everyone may use the magic door (as in a new world).
data remove storage slf:world magic_door_locked
tellraw @s {"text":"The magic door is open to everyone.","color":"gold"}
