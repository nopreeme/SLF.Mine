clear @s minecraft:paper[minecraft:item_model="slf:sealed_letter"] 1
scoreboard players set @s slf.q.letter 2
scoreboard players add @s slf.exp 250
scoreboard players add @s slf.mahni 100
tag @s add slf.trusted_of_garren
give @s minecraft:bread[minecraft:item_name={text:"Fresh-Baked Bread",color:"gold",italic:false},minecraft:rarity="rare",minecraft:lore=[{text:"From home. A full heal.",color:"gray",italic:true}],minecraft:consumable={consume_seconds:1.6f,animation:"eat",sound:"minecraft:entity.generic.eat",has_consume_particles:true,on_consume_effects:[{type:"minecraft:apply_effects",effects:[{id:"minecraft:instant_health",amplifier:4,duration:1}]}]}] 1
function slf:dialog/say/letter_end_1
function slf:dialog/say/letter_end_2
function slf:dialog/done/letter
