# As a Goblin Chief, at it: the cry. Every goblin within 14 blocks is fast and strong for 8 seconds.
playsound minecraft:item.goat_horn.sound.2 hostile @a ~ ~ ~ 2 1.3
playsound minecraft:entity.ravager.roar hostile @a ~ ~ ~ 1 1.5
particle minecraft:sonic_boom ^ ^1.7 ^0.8
function slf:vfx/goblin_war_cry
execute as @e[type=minecraft:zombie,tag=slf.goblin,distance=..14] at @s run function slf:mob/goblin_chief/rouse
execute as @a[distance=..20,gamemode=!creative,gamemode=!spectator] unless score @s slf.cry_told matches 1 run function slf:mob/goblin_chief/tell
