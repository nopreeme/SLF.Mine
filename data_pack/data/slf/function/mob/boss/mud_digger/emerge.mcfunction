# Runs as the Mud Digger underground: it bursts out of the ground where the ring is (warn).
scoreboard players set @s slf.timer 0
tag @s remove slf.hunting
tag @s remove slf.dug
data merge entity @s {Invulnerable:0b,NoAI:0b,CustomNameVisible:1b}
scoreboard players set @e[tag=slf.main_mud_digger] slf.pose 5
scoreboard players set @e[tag=slf.main_mud_digger] slf.frame 0
kill @e[tag=slf.fx_digger_warn]
execute at @s rotated ~ 0 run function slf:mob/boss/mud_digger/burst
