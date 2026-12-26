# Runs as a player caught in the Mud Digger's quake.
effect give @s minecraft:slowness 3 255 true
effect give @s minecraft:mining_fatigue 3 4 true
function slf:ui/notice/marsh_quake
execute rotated ~ 0 run function slf:fx/digger_grip
