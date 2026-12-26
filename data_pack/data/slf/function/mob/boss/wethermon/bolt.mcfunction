# As the mark of a bolt, at it: lightning. Everyone within 1.8 blocks is hit.
kill @s
execute unless entity @e[tag=slf.boss_wethermon,limit=1] run return 0
function slf:fx/wethermon_bolt
playsound minecraft:entity.lightning_bolt.impact hostile @a[distance=..32] ~ ~ ~ 1 1.2
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..1.8] run damage @s 16 minecraft:lightning_bolt by @e[tag=slf.boss_wethermon,limit=1]
