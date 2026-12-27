scoreboard players set @s slf.q.outskirts 2
scoreboard players add @s slf.exp 100
scoreboard players add @s slf.mahni 20
function slf:give/iron_dagger
function slf:dialog/say/outskirts_end
function slf:dialog/done/outskirts
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
