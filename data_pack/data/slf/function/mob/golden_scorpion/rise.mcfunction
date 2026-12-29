# As a Golden Scorpion below half its health, under the night sky: it lifts its claws to the moon.
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
tag @s add slf.gs_bask
scoreboard players set @s slf.scorp 300
playsound minecraft:block.beacon.activate hostile @a ~ ~ ~ 3 1.4
execute as @a[distance=..32] run function slf:ui/notice/moonlight
