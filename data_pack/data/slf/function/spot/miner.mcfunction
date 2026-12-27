# As a player who looks for Tomic, at his dig: what is left of him, once for each player.
scoreboard players operation #me slf.pid = @s slf.pid
scoreboard players set #here slf.tmp 0
execute as @e[type=minecraft:marker,tag=slf.miner_site,distance=..16] if score @s slf.pid = #me slf.pid run scoreboard players set #here slf.tmp 1
execute if score #here slf.tmp matches 0 run function slf:quest/miner/site
