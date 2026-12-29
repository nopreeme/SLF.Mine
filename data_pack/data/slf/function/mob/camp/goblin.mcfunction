# A goblin of a camp, level 5-8.
execute store result score #spawn_lv slf.mob_level run random value 5..8
execute if entity @e[type=minecraft:marker,tag=slf.area.firstia] run function slf:mob/by_distance {town:"firstia",lo:4,hi:9,near:220,step:130}
function slf:mob/goblin/spawn
tag @n[type=minecraft:zombie,tag=slf.goblin,tag=!slf.camp_mob,distance=..1] add slf.camp_mob
