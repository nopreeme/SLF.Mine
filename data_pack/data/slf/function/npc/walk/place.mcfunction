# {x, y, z, town, ...}: a new walker at the end of this leg, unless the place is not loaded or taken, or (once the town is open) a player would see it appear.
$execute positioned $(x) $(y) $(z) if loaded ~ ~ ~ if block ~ ~ ~ #slf:walk_through unless entity @e[type=minecraft:mannequin,distance=..1.5,limit=1] if function slf:npc/walk/unseen run function slf:npc/walk/$(town)/body
