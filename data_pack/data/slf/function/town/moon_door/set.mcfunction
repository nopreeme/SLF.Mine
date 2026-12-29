# Admin: stand at the middle of the glowing wall (three by three) that hides the way into the Hidden Garden. The hall lies to the east of it, the
# passage to the west (tools/world/grotto.py: DOOR). From now on it opens on nights of the full moon only. slf:town/moon_door/remove ends it.
kill @e[type=minecraft:marker,tag=slf.moon_door]
summon minecraft:marker ~ ~ ~ {Tags:["slf.moon_door"]}
execute align xyz run function slf:town/moon_door/shut
tellraw @s {"text":"The moss here goes dark on nights of the full moon.","color":"gold"}
