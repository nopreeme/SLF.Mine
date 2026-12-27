scoreboard players set @s slf.q.miner 3
scoreboard players add @s slf.exp 300
scoreboard players add @s slf.mahni 100
function slf:give/reinforced_pickaxe
scoreboard players operation #me slf.pid = @s slf.pid
execute as @e[tag=slf.miner_site] if score @s slf.pid = #me slf.pid run kill @s
function slf:dialog/say/miner_end
function slf:dialog/done/miner
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
function slf:dialog/offer/reeds
