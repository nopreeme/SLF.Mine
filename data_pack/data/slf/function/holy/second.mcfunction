# Every second (mob/tick): Holy Water and the curse wear off.
scoreboard players remove @a[scores={slf.holy=1..}] slf.holy 1
execute as @a[scores={slf.holy=0}] run function slf:ui/notice/holy_over
scoreboard players reset @a[scores={slf.holy=0}] slf.holy
execute at @a[scores={slf.holy=1..}] run particle minecraft:end_rod ~ ~0.6 ~ 0.35 0.5 0.35 0.01 2
execute at @a[scores={slf.hex=1..}] run particle minecraft:dust{color:[0.42,0.12,0.6],scale:1.4} ~ ~1 ~ 0.35 0.6 0.35 0 6
scoreboard players remove @a[scores={slf.hex=1..}] slf.hex 1
execute as @a[scores={slf.hex=0}] run function slf:holy/lift
scoreboard players reset @a[scores={slf.hex=0}] slf.hex
