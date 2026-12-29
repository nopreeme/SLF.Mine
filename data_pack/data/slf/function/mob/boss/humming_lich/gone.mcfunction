# Every tick once the Humming Lich is dead (or gone): its other bodies go up in smoke, its own sinks and bursts into light. Its curse is lifted.
execute at @e[type=minecraft:husk,tag=slf.lich_shade] run particle minecraft:large_smoke ~ ~1.2 ~ 0.5 1 0.5 0.03 30
execute as @e[type=minecraft:husk,tag=slf.lich_shade] on passengers run kill @s
execute as @e[type=minecraft:husk,tag=slf.lich_shade] run tp @s ~ -400 ~
kill @e[type=minecraft:husk,tag=slf.lich_shade]
kill @e[tag=slf.strike,tag=slf.grudge]
scoreboard players set @a[scores={slf.hex=1..}] slf.hex 1
scoreboard players add #lich slf.pose 1
execute if score #lich slf.pose matches 2.. as @e[tag=slf.main_humming_lich,limit=1] at @s run function slf:mob/boss/humming_lich/fall
