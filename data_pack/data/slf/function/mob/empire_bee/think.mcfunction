# As an Empire Bee, twice a second: whoever hunts and has no prey goes for the nearest player within 24 blocks that it can see.
#   Hunters and Queens always hunt, except Hunters that have lost their Queen (slf.eb_lost)
#   Workers only at a Queen's command (slf.eb_swarm)
scoreboard players set @s slf.bee 10
execute if entity @s[tag=slf.eb_swarm] unless entity @e[type=minecraft:bee,tag=slf.empire_bee_queen,distance=..64] run return run function slf:mob/empire_bee/scatter
execute if entity @s[tag=slf.eb_lost] run return 0
execute if entity @s[tag=slf.empire_bee_worker,tag=!slf.eb_swarm] run return 0
scoreboard players set #prey slf.bee 0
execute on target run scoreboard players set #prey slf.bee 1
execute if score #prey slf.bee matches 1 run return 0
execute unless entity @a[distance=..24,gamemode=!creative,gamemode=!spectator] run return 0
function slf:mob/empire_bee/anger
