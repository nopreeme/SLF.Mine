# Admin: the Upper Tier is open to everyone. Run it near the gate: markers in unloaded chunks can't be removed.
kill @e[type=minecraft:marker,tag=slf.upper_gate]
tellraw @s {"text":"The gate of the Upper Tier is open to everyone.","color":"gold"}
