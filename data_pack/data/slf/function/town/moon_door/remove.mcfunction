# Admin: the way into the Hidden Garden stays open. Run it near the door: markers in unloaded chunks can't be removed.
execute at @e[type=minecraft:marker,tag=slf.moon_door] run fill ~ ~-1 ~-1 ~ ~1 ~1 minecraft:air
kill @e[type=minecraft:marker,tag=slf.moon_door]
tellraw @s {"text":"The way into the Hidden Garden is open for good.","color":"gold"}
