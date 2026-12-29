# Runs as the Humming Lich at half its health: it folds up, and seven bodies rise (split animation, tick 28: seven).
tag @s add slf.phase2
tellraw @a[distance=..64] {"text":"The Humming Lich tears itself apart. Seven voices hum!","color":"dark_purple","bold":true}
playsound minecraft:entity.wither.ambient hostile @a[distance=..64] ~ ~ ~ 2 0.5
function slf:mob/boss/humming_lich/play {pose:5}
