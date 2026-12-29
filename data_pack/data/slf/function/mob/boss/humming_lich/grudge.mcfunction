# As a mark of the Grudge, at it: miasma bursts out of the ground. Everyone within 1.9 blocks takes 9 damage and is cursed.
kill @s
execute unless entity @e[tag=slf.humming_lich,limit=1] run return 0
function slf:fx/lich_grudge
playsound minecraft:entity.evoker_fangs.attack hostile @a[distance=..32] ~ ~ ~ 1 0.6
playsound minecraft:block.sculk_shrieker.break hostile @a[distance=..32] ~ ~ ~ 1 0.5
execute as @a[gamemode=!creative,gamemode=!spectator,distance=..1.9] run function slf:mob/boss/humming_lich/curse {damage:9}
