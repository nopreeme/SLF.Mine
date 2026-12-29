# Admin: the magic doors lead nowhere any more. Run it near a door: marks in unloaded chunks can't be removed, but without the places they do nothing.
kill @e[type=minecraft:marker,tag=slf.magic_door]
data remove storage slf:world magic_door
tellraw @s {"text":"The magic doors are gone.","color":"gold"}
