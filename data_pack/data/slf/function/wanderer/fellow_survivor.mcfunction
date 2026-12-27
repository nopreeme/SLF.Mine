# Fellow Survivor (design doc V9, 6.5): Garren recognises a Wanderer who made it through the bridge, and opens his questline
# without the beef delivery.
function slf:dialog/say/fellow_survivor_1
function slf:dialog/say/fellow_survivor_2
function slf:dialog/say/fellow_survivor_3
function slf:dialog/say/fellow_survivor_4
scoreboard players set @s slf.q.delivery 2
tag @s add slf.fellow_survivor
tag @s add slf.garren_customer
scoreboard players add @s slf.exp 150
scoreboard players add @s slf.mahni 75
give @s minecraft:mushroom_stew[minecraft:item_name={text:"Garren's Full Meal",color:"gold",italic:false},minecraft:consumable={consume_seconds:1.6f,animation:"eat",sound:"minecraft:entity.generic.eat",has_consume_particles:true,on_consume_effects:[{type:"minecraft:apply_effects",effects:[{id:"minecraft:instant_health",amplifier:2,duration:1},{id:"minecraft:saturation",amplifier:4,duration:1}]}]}] 1
function slf:dialog/done/fellow_survivor
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
