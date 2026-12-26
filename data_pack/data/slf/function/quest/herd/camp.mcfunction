# Runs as the player, at the camp spot.
function slf:npc/body/daughter
tag @n[tag=slf.npc.daughter,distance=..1] add slf.scene_new
summon minecraft:cow ~3 ~ ~2 {Tags:["slf.herd","slf.scene_new"],PersistenceRequired:1b,CustomName:{text:"Farmer's Cow",color:"yellow"}}
summon minecraft:cow ~-3 ~ ~2 {Tags:["slf.herd","slf.scene_new"],PersistenceRequired:1b,CustomName:{text:"Farmer's Cow",color:"yellow"}}
summon minecraft:cow ~ ~ ~4 {Tags:["slf.herd","slf.scene_new"],PersistenceRequired:1b,CustomName:{text:"Farmer's Cow",color:"yellow"}}
execute positioned ~2 ~ ~-2 run function slf:quest/herd/raider
execute positioned ~-2 ~ ~-2 run function slf:quest/herd/raider
execute positioned ~ ~ ~-4 run function slf:quest/herd/raider
scoreboard players operation @e[tag=slf.scene_new] slf.pid = #me slf.pid
tag @e[tag=slf.scene_new] remove slf.scene_new
