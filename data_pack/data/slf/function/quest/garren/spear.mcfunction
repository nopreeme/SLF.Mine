# Garren makes the Ravenous Serpent Spear (貪食の蛇槍) from the Ravenous Snake's materials. Runs as a player who talks to
# him carrying a Ravenous Fang (npc/garren). Returns 1 when Garren has spoken (he made the spear, or said for the first
# time what he needs), 0 to let him carry on with his quests.
execute store result score #scales slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:devourers_scale"] 0
execute store result score #hair slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:python_white_hair"] 0
execute if score #scales slf.tmp matches 2.. if score #hair slf.tmp matches 1.. if score @s slf.mahni matches 100.. run return run function slf:quest/garren/spear_forge
execute if entity @s[tag=slf.spear_offered] run return 0
tag @s add slf.spear_offered
tellraw @s ["",{"text":"[Garren] ","color":"gold"},{"text":"Is that the Ravenous Snake's fang? Still wet with venom... I could make a spear of that. Bring me two of its scales, a lock of its white hair and 100 Mahni for the work.","color":"white"}]
tellraw @s ["",{"text":"Ravenous Serpent Spear: ","color":"dark_purple"},{"text":"Ravenous Fang ✔, Devourer's Scale ","color":"gray"},{"score":{"name":"#scales","objective":"slf.tmp"},"color":"yellow"},{"text":"/2, Python White Hair ","color":"gray"},{"score":{"name":"#hair","objective":"slf.tmp"},"color":"yellow"},{"text":"/1, 100 Mahni","color":"gray"}]
return 1
