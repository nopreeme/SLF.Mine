scoreboard players set @s slf.q.thirdrema 3
scoreboard players add @s slf.exp 500
scoreboard players add @s slf.mahni 200
tag @s add slf.thirdrema_unlocked
function slf:give/plated_vambraces
function slf:dialog/say/thirdrema_end
function slf:dialog/done/thirdrema
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
