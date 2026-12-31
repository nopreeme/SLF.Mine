# Every second (mob/tick) as the mark in the Upper Tier's gate, at it: players below level 30 who are past it are sent back.
execute positioned ~-190 ~-3 ~-74 as @a[gamemode=!creative,gamemode=!spectator,scores={slf.level=..29},dx=188,dy=90,dz=234] at @e[type=minecraft:marker,tag=slf.upper_gate,sort=nearest,limit=1] run function slf:town/upper/turn_back
