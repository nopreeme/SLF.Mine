# As the body's main bone, at it: the wind runs down the lane. Hit: whoever is before him, within 11 blocks, and not more than 1.6 to
# either side (a circle of 100 blocks is as good as a straight line here).
function slf:fx/wethermon_slash
playsound minecraft:entity.breeze.shoot hostile @a[distance=..48] ~ ~ ~ 2 0.7
playsound minecraft:entity.player.attack.sweep hostile @a[distance=..48] ~ ~ ~ 2 0.5
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..12] positioned ^100 ^ ^ if entity @s[distance=..101.6] positioned ^-200 ^ ^ if entity @s[distance=..101.6] positioned ^100 ^ ^100 if entity @s[distance=..100] positioned ^ ^ ^-189 if entity @s[distance=..100] run damage @s 26 minecraft:mob_attack by @e[tag=slf.boss_wethermon,limit=1]
