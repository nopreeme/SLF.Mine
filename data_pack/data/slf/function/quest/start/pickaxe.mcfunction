scoreboard players set @s slf.q.pickaxe 1
give @s minecraft:iron_pickaxe[minecraft:item_model="slf:miner_pickaxe",minecraft:item_name={text:"Garren's Iron Pickaxe",color:"white",italic:false},minecraft:lore=[{text:"On loan. Bring back ore.",color:"gray",italic:true}]] 1
function slf:dialog/say/pickaxe_start
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
