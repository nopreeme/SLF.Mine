# At a find that was just laid down: it never despawns, can be taken at once and counts as part of the scene.
execute as @e[type=minecraft:item,distance=..1,limit=1,sort=nearest] run data merge entity @s {Age:-32768s,PickupDelay:0s,Tags:["slf.scene_new"]}
