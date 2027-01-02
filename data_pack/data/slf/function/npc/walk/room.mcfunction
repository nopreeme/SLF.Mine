# Returns 1 if one can stand here: nothing in the way, ground below, nobody near
execute unless block ~ ~ ~ #slf:walk_through run return 0
execute if block ~ ~-1 ~ #slf:walk_through run return 0
execute if entity @e[type=minecraft:mannequin,distance=..0.6,limit=1] run return 0
execute if entity @a[distance=..0.7,gamemode=!spectator,limit=1] run return 0
return 1
