# Every second as the Humming Lich, at it: the next note of its tune. It can be heard long before it can be seen.
scoreboard players add #hum slf.timer 1
execute if score #hum slf.timer matches 8.. run scoreboard players set #hum slf.timer 0
execute if score #hum slf.timer matches 0 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.63
execute if score #hum slf.timer matches 1 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.75
execute if score #hum slf.timer matches 2 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.71
execute if score #hum slf.timer matches 3 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.94
execute if score #hum slf.timer matches 4 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.84
execute if score #hum slf.timer matches 5 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.71
execute if score #hum slf.timer matches 6 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.63
execute if score #hum slf.timer matches 7 run playsound minecraft:block.note_block.flute hostile @a[distance=..64] ~ ~ ~ 3 0.6
playsound minecraft:block.note_block.didgeridoo hostile @a[distance=..48] ~ ~ ~ 1 0.5
particle minecraft:dust{color:[0.42,0.12,0.6],scale:3} ~ ~1 ~ 1.6 0.8 1.6 0 14
