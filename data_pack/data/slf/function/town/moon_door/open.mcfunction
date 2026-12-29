# At the middle of the door.
fill ~ ~-1 ~-1 ~ ~1 ~1 minecraft:air
particle minecraft:block{block_state:"minecraft:moss_block"} ~ ~ ~ 0.3 0.9 0.9 0.1 90
playsound minecraft:block.moss.break block @a[distance=..20] ~ ~ ~ 1.5 0.6
playsound minecraft:block.amethyst_block.chime block @a[distance=..20] ~ ~ ~ 1.5 0.5
execute if predicate slf:full_moon_night run tellraw @a[distance=..10] {"text":"The moss does not glow here. Behind it a passage leads into the rock.","color":"light_purple","italic":true}
