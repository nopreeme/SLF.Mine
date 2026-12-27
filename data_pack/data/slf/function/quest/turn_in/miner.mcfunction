scoreboard players set @s slf.q.miner 3
scoreboard players add @s slf.exp 300
scoreboard players add @s slf.mahni 100
give @s minecraft:iron_pickaxe[minecraft:item_model="slf:reinforced_pickaxe",minecraft:item_name={text:"Iron Pickaxe (Reinforced)",color:"aqua",italic:false},minecraft:enchantments={"minecraft:efficiency":2,"minecraft:unbreaking":2},minecraft:enchantment_glint_override=false] 1
scoreboard players operation #me slf.pid = @s slf.pid
execute as @e[tag=slf.miner_site] if score @s slf.pid = #me slf.pid run kill @s
function slf:dialog/say/miner_end
function slf:dialog/done/miner
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1.4
function slf:dialog/offer/reeds
