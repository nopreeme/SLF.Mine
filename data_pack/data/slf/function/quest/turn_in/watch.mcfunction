scoreboard players set @s slf.q.watch 3
scoreboard players add @s slf.exp 125
scoreboard players add @s slf.mahni 40
tag @s add slf.garren_quest_unlocked
give @s minecraft:leather_chestplate[minecraft:dyed_color=4876170,minecraft:item_name={text:"Guard Issue Cloak",color:"aqua",italic:false}] 1
scoreboard players operation #me slf.pid = @s slf.pid
execute as @e[tag=slf.sighting] if score @s slf.pid = #me slf.pid run kill @s
function slf:dialog/say/watch_end
function slf:dialog/done/watch
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
tag @s remove slf.watch_sighted
