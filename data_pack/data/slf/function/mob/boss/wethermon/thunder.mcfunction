# Runs as Wethermon: Thunderclap. He holds the blade over his head and calls the lightning down four times (volley).
function slf:mob/boss/wethermon/play {pose:4}
playsound minecraft:item.trident.thunder hostile @a[distance=..48] ~ ~ ~ 1 1.4
