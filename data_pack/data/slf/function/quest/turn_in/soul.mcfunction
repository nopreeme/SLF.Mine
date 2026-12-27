scoreboard players set @s slf.q.soul 3
scoreboard players add @s slf.exp 300
scoreboard players add @s slf.mahni 100
scoreboard players add @s slf.sp_points 10
# (the same Vorpal Choppers the Vorpal Bunnies drop)
function slf:give/vorpal_chopper
function slf:dialog/say/soul_end
function slf:dialog/done/soul
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
