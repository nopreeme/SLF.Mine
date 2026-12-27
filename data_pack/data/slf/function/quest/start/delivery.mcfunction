scoreboard players set @s slf.q.delivery 1
give @s minecraft:paper[minecraft:item_model="slf:beef_package",minecraft:item_name={text:"Sealed Beef Package",color:"yellow",italic:false},minecraft:lore=[{text:"For Garren, at the armor shop in Secondil.",color:"gray",italic:true}]] 1
function slf:dialog/say/delivery_start
playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 0.4 1.6
