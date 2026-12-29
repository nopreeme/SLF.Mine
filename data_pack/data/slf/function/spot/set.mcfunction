# Admin, macro. Argument: id (miner: Tomic's dig, redcaps: the Redcaps' camp, digger: the Mud Digger's canyon). The place where you stand is
# where that quest happens from now on, instead of 50 to 60 blocks from whoever gives it. slf:spot/remove takes all three away.
$kill @e[type=minecraft:marker,tag=slf.spot_$(id)]
$summon minecraft:marker ~ ~ ~ {Tags:["slf.spot","slf.spot_$(id)"]}
$execute store result storage slf:world spot.$(id).x int 1 run data get entity @s Pos[0]
$execute store result storage slf:world spot.$(id).y int 1 run data get entity @s Pos[1]
$execute store result storage slf:world spot.$(id).z int 1 run data get entity @s Pos[2]
$tellraw @s {"text":"This is the place for: $(id)","color":"gold"}
