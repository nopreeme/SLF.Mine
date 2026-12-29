# At a place for the raiders' camp: 1 if it is open ground, not a roof, a field or a street, and not inside Firstia's walls. After 40 tries any place will do.
execute if score #tries slf.tmp matches 40.. run return 1
execute if entity @e[type=minecraft:marker,tag=slf.area.firstia,distance=..95] run return 0
execute unless block ~ ~-1 ~ #slf:camp_ground run return 0
execute unless block ~3 ~-1 ~2 #slf:camp_ground unless block ~3 ~-2 ~2 #slf:camp_ground run return 0
execute unless block ~-3 ~-1 ~2 #slf:camp_ground unless block ~-3 ~-2 ~2 #slf:camp_ground run return 0
return 1
