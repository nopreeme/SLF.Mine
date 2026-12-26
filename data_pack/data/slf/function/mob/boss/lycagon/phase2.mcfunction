# Runs as Lycagon the first time its health drops below 40%: from now on its shadow splits.
tag @s add slf.phase2
tellraw @a[distance=..64] {"text":"Lycagon's shadow splits. The night has more than one pair of eyes...","color":"dark_purple","italic":true}
playsound minecraft:entity.warden.roar hostile @a[distance=..48] ~ ~ ~ 2 1.3
