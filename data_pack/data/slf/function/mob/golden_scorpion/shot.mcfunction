# Where the shot lands: attack + 6 within 2.2 blocks.
function slf:fx/acid_shot
scoreboard players set #more slf.gold 6
execute as @a[distance=..2.2,gamemode=!creative,gamemode=!spectator] run function slf:mob/golden_scorpion/corrode
playsound minecraft:block.lava.extinguish hostile @a ~ ~ ~ 2 0.8
playsound minecraft:entity.llama.spit hostile @a ~ ~ ~ 3 0.5
