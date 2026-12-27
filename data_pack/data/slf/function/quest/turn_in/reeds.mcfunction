scoreboard players set @s slf.q.reeds 4
scoreboard players add @s slf.exp 400
scoreboard players add @s slf.mahni 125
give @s minecraft:iron_axe[minecraft:item_model="slf:redcap_axe",minecraft:item_name={text:"Redcap Iron Axe",color:"red",italic:false},minecraft:lore=[{text:"Forged iron. Someone is teaching them.",color:"gray",italic:true}]] 1
scoreboard players operation #me slf.pid = @s slf.pid
execute as @e[tag=slf.patrol] if score @s slf.pid = #me slf.pid run tp @s ~ -400 ~
execute as @e[tag=slf.reeds_camp] if score @s slf.pid = #me slf.pid run kill @s
function slf:dialog/say/reeds_end
function slf:dialog/done/reeds
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
