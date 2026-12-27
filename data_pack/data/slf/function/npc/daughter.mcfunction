# The Farmer's Daughter: rescued once her captors (this player's raiders) are gone; she runs home to the farmer.
scoreboard players operation #me slf.pid = @s slf.pid
execute unless score @e[tag=slf.talking,limit=1] slf.pid = #me slf.pid run return run function slf:dialog/say/daughter_stranger
scoreboard players set #raiders slf.tmp 0
execute as @e[tag=slf.raider] if score @s slf.pid = #me slf.pid run scoreboard players add #raiders slf.tmp 1
execute if score #raiders slf.tmp matches 1.. run return run function slf:dialog/say/daughter_goblins
scoreboard players set @s slf.q.daughter 1
function slf:dialog/say/daughter_saved
execute as @e[tag=slf.talking] at @s run particle minecraft:poof ~ ~0.5 ~ 0.3 0.3 0.3 0.02 10
execute as @e[tag=slf.talking] run tp @s @e[tag=slf.npc.farmer,limit=1,sort=nearest]
execute as @e[tag=slf.talking] at @s run tp @s ^1 ^ ^1
# (she faces the way she stands now: npc/look)
scoreboard players reset @e[tag=slf.talking] slf.npc_yaw
tag @e[tag=slf.talking] remove slf.looking
function slf:dialog/note/herd_saved
