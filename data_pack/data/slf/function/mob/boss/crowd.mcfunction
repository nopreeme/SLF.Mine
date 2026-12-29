# Macro, at a boss as it appears: its health (storage slf:mob hp) for one player, and more for each further one within 64 blocks (up to six).
$scoreboard players set #hp slf.tmp $(alone)
execute store result score #crowd slf.tmp if entity @a[distance=..64,gamemode=!creative,gamemode=!spectator]
scoreboard players remove #crowd slf.tmp 1
execute if score #crowd slf.tmp matches ..-1 run scoreboard players set #crowd slf.tmp 0
execute if score #crowd slf.tmp matches 6.. run scoreboard players set #crowd slf.tmp 5
$scoreboard players set #k slf.tmp $(each)
scoreboard players operation #crowd slf.tmp *= #k slf.tmp
scoreboard players operation #hp slf.tmp += #crowd slf.tmp
execute store result storage slf:mob hp int 1 run scoreboard players get #hp slf.tmp
