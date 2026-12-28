scoreboard players set @s slf.q.brute 2
scoreboard players add @s slf.exp 150
scoreboard players add @s slf.mahni 40
function slf:give/beginner_leather_chestplate
function slf:dialog/say/brute_end
function slf:dialog/done/brute
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
