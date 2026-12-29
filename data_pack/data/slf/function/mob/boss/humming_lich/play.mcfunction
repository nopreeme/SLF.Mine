# Macro, runs as the Humming Lich: it stops and starts a movement (pose: the number in act).
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
execute at @s facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..32] feet run rotate @s ~ 0
$scoreboard players set @e[tag=slf.main_humming_lich,limit=1] slf.pose $(pose)
scoreboard players set @e[tag=slf.main_humming_lich,limit=1] slf.frame 0
