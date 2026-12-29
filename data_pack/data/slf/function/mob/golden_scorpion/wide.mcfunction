# Where the wide spray lands: attack within 3.6 blocks.
function slf:fx/acid_wide
scoreboard players set #more slf.gold 0
execute as @a[distance=..3.6,gamemode=!creative,gamemode=!spectator] run function slf:mob/golden_scorpion/corrode
playsound minecraft:block.lava.extinguish hostile @a ~ ~ ~ 2 0.6
playsound minecraft:entity.llama.spit hostile @a ~ ~ ~ 3 0.4
