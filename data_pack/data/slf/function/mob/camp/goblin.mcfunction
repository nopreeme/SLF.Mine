# A goblin of a camp, level 5-8.
execute store result score #spawn_lv slf.mob_level run random value 5..8
function slf:mob/goblin/spawn
tag @n[type=minecraft:zombie,tag=slf.goblin,tag=!slf.camp_mob,distance=..1] add slf.camp_mob
