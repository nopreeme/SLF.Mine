# Runs as the Mud Digger underground, a second before it bursts out: it stops where it is, and a ring on the ground shows what it will
# hit. Whoever is out of the ring by then is safe. A target it has not caught up with: it is there now.
execute unless entity @a[tag=slf.digger_target] run function slf:mob/boss/mud_digger/stalk
tag @s remove slf.hunting
execute if entity @s[tag=!slf.phase2] unless entity @a[tag=slf.digger_target,distance=..3] at @a[tag=slf.digger_target,limit=1] run tp @s ^ ^ ^2 facing entity @a[tag=slf.digger_target,limit=1] feet
execute if entity @s[tag=slf.phase2] unless entity @a[tag=slf.digger_target,distance=..1] at @a[tag=slf.digger_target,limit=1] run tp @s ~ ~ ~
execute at @s rotated ~ 0 run function slf:fx/digger_warn
execute at @s run playsound minecraft:entity.warden.dig hostile @a[distance=..32] ~ ~ ~ 1.5 1.2
