# Every second (mob/tick) as the mark in the middle of the door, at it. Open: it shuts when the full moon's night is over and nobody is near.
execute if block ~ ~ ~ minecraft:air if predicate slf:full_moon_night run return 0
execute if block ~ ~ ~ minecraft:air if entity @a[gamemode=!spectator,distance=..6] run return 0
execute if block ~ ~ ~ minecraft:air run return run function slf:town/moon_door/shut
# From the passage it always opens, so that nobody is ever locked in.
execute positioned ~-3 ~ ~ if entity @a[gamemode=!spectator,distance=..2.7] run return run execute positioned ~3 ~ ~ run function slf:town/moon_door/open
# On a night of the full moon the moss is dark, and gives way to whoever looks at it closely.
execute unless predicate slf:full_moon_night unless block ~ ~ ~ minecraft:waxed_chiseled_copper run return run function slf:town/moon_door/shut
execute unless predicate slf:full_moon_night run return 0
execute unless block ~ ~ ~ minecraft:moss_block run fill ~ ~-1 ~-1 ~ ~1 ~1 minecraft:moss_block
execute if entity @a[gamemode=!spectator,distance=..3] run function slf:town/moon_door/open
