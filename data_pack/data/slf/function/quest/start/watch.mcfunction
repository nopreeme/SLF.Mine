scoreboard players set @s slf.q.watch 1
scoreboard players set @s slf.q.watch_t 0
function slf:dialog/say/watch_start
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
