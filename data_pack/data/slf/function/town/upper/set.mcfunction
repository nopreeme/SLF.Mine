# Admin: stand in the gate of Thirdrema's Upper Tier. From now on only players of level 30 or higher get in (slf:town/upper/remove ends it).
# The Upper Tier has to lie to the west of the gate, as on the world map (tools/world/thirdrema.py: PASS is the same level).
kill @e[type=minecraft:marker,tag=slf.upper_gate]
summon minecraft:marker ~ ~ ~ {Tags:["slf.upper_gate"]}
tellraw @s {"text":"The guards watch this gate now: level 30 and above.","color":"gold"}
