scoreboard players set @s slf.q.guardian 2
scoreboard players add @s slf.exp 300
scoreboard players add @s slf.mahni 100
give @s minecraft:paper[minecraft:item_model="slf:devourers_scale",minecraft:item_name={text:"Devourer's Scale",color:"gold",italic:false},minecraft:lore=[{text:"A square piece of hardened scale from the Ravenous Snake.",color:"gray",italic:true}]] 1
give @s minecraft:paper[minecraft:item_model="slf:python_white_hair",minecraft:item_name={text:"Python White Hair",color:"gold",italic:false},minecraft:lore=[{text:"A lock of white hair from the Ravenous Snake's mane.",color:"gray",italic:true}]] 1
function slf:dialog/say/guardian_end
function slf:dialog/done/guardian
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
