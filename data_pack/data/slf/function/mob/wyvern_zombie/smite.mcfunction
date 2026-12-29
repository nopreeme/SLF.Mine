# As the heap, at it: holy power scatters the bones. The kill counts for whoever struck.
particle minecraft:end_rod ~ ~0.6 ~ 0.8 0.4 0.8 0.15 40
playsound minecraft:block.beacon.deactivate hostile @a ~ ~ ~ 1.5 1.6
damage @s 1000 slf:shared_pain by @a[tag=slf.wz_holy,limit=1]
tag @a remove slf.wz_holy
