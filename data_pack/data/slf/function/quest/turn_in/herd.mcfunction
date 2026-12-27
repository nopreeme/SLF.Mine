scoreboard players set @s slf.q.herd 2
scoreboard players add @s slf.exp 120
scoreboard players add @s slf.mahni 30
give @s minecraft:milk_bucket[minecraft:item_name={text:"Fresh Milk Bundle",color:"white",italic:false}] 1
scoreboard players operation #me slf.pid = @s slf.pid
execute as @e[tag=slf.herd] if score @s slf.pid = #me slf.pid run data remove entity @s CustomName
execute as @e[tag=slf.herd] if score @s slf.pid = #me slf.pid run tag @s remove slf.herd
execute as @e[tag=slf.npc.daughter] if score @s slf.pid = #me slf.pid run kill @s
function slf:dialog/say/herd_end
function slf:dialog/done/herd
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
function slf:npc/farmer_serpent
