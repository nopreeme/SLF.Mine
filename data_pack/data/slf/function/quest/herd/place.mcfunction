# Macro, at the farmer. Argument: yaw (a random direction). The camp goes 40 blocks out, on the surface; where the ground is no good, somewhere else.
$execute rotated $(yaw) 0 positioned ^ ^ ^40 positioned over motion_blocking_no_leaves if function slf:quest/herd/good_ground run return run function slf:quest/herd/camp
scoreboard players add #tries slf.tmp 1
execute store result storage slf:quest yaw int 1 run random value 0..359
function slf:quest/herd/place with storage slf:quest
