# As an Empire Bee, at it: angry for 20 seconds at the nearest player.
execute store result score #until slf.bee run time query gametime
scoreboard players add #until slf.bee 400
data modify entity @s angry_at set from entity @p[gamemode=!creative,gamemode=!spectator] UUID
execute store result entity @s anger_end_time long 1 run scoreboard players get #until slf.bee
