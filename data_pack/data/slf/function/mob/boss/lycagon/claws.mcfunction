# As the mark of one of Lycagon's shadows, at it: claws come out of the ground. Everyone within 2 blocks is hit.
kill @s
execute unless entity @e[tag=slf.boss_lycagon,limit=1] run return 0
execute facing entity @p[distance=..16] feet rotated ~ 0 run function slf:fx/lycagon_claws
playsound minecraft:entity.player.attack.sweep hostile @a[distance=..24] ~ ~ ~ 1.2 0.6
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..2] run damage @s 14 minecraft:mob_attack by @e[tag=slf.boss_lycagon,limit=1]
