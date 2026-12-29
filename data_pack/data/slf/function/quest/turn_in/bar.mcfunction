scoreboard players set @s slf.q.bar 5
scoreboard players add @s slf.exp 60
scoreboard players add @s slf.mahni 20
function slf:give/strong_ale
function slf:dialog/say/bar_end
function slf:dialog/done/bar
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
