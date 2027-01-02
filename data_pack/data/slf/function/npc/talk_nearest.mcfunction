# Runs as a player: the NPC they clicked (npc/talk), or else the nearest one within 6 blocks, talks to them. (Tests call this directly.)
function slf:player/init_scores
execute unless entity @e[tag=slf.talking,distance=..8] run tag @e[tag=slf.npc,distance=..6,sort=nearest,limit=1] add slf.talking
# (somebody who walks about stops for it)
execute as @e[tag=slf.talking,tag=slf.walker] at @s run function slf:npc/walk/stop
# Already talking with this one: the click goes on to the next page (slf:talk/person ends a talk with somebody else).
execute if function slf:talk/person run return run function slf:talk/clicked
execute if entity @e[tag=slf.talking,tag=slf.npc.elder] run function slf:npc/elder
execute if entity @e[tag=slf.talking,tag=slf.npc.alchemist] run function slf:npc/alchemist
execute if entity @e[tag=slf.talking,tag=slf.npc.guard_captain] run function slf:npc/guard_captain
execute if entity @e[tag=slf.talking,tag=slf.npc.farmer] run function slf:npc/farmer
execute if entity @e[tag=slf.talking,tag=slf.npc.daughter] run function slf:npc/daughter
execute if entity @e[tag=slf.talking,tag=slf.npc.garren] run function slf:npc/garren
execute if entity @e[tag=slf.talking,tag=slf.npc.forgemaster] run function slf:npc/forgemaster
execute if entity @e[tag=slf.talking,tag=slf.npc.marrow] run function slf:npc/marrow
execute if entity @e[tag=slf.talking,tag=slf.npc.lysa] run function slf:npc/lysa
execute if entity @e[tag=slf.talking,tag=slf.npc.halvor] run function slf:npc/halvor
execute if entity @e[tag=slf.talking,tag=slf.npc.borric] run function slf:npc/borric
execute if entity @e[tag=slf.talking,tag=slf.npc.bartender] run function slf:npc/bartender
execute if entity @e[tag=slf.talking,tag=slf.npc.gardener] run function slf:npc/gardener
execute if entity @e[tag=slf.talking,tag=slf.npc_folk] run function slf:npc/folk
tag @e[tag=slf.talking] remove slf.talking
