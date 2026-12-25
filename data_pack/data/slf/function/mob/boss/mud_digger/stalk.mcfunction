# Runs as the Mud Digger underground: it picks its target (the only player near if there is just one - "Solo Killer" - otherwise
# a random one) and its fin comes after them (hunt).
execute store result score #n slf.tmp if entity @a[gamemode=!creative,gamemode=!spectator,distance=..32]
tag @a remove slf.digger_target
execute if score #n slf.tmp matches 1 run tag @p[gamemode=!creative,gamemode=!spectator,distance=..32] add slf.digger_target
execute if score #n slf.tmp matches 2.. run tag @r[gamemode=!creative,gamemode=!spectator,distance=..32] add slf.digger_target
tag @s add slf.hunting
