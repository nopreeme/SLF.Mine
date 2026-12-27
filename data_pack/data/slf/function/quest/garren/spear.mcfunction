# Garren makes the Ravenous Serpent Spear (貪食の蛇槍) from the Ravenous Snake's materials. Runs as a player who talks to
# him carrying a Ravenous Fang (npc/garren). Returns 1 when Garren has spoken (he made the spear, or said for the first
# time what he needs), 0 to let him carry on with his quests.
execute store result score #scales slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:devourers_scale"] 0
execute store result score #hair slf.tmp run clear @s minecraft:paper[minecraft:item_model="slf:python_white_hair"] 0
execute if score #scales slf.tmp matches 2.. if score #hair slf.tmp matches 1.. if score @s slf.mahni matches 100.. run return run function slf:quest/garren/spear_forge
execute if entity @s[tag=slf.spear_offered] run return 0
tag @s add slf.spear_offered
function slf:dialog/say/spear_offer
scoreboard players operation @s slf.note1 = #scales slf.tmp
scoreboard players operation @s slf.note2 = #hair slf.tmp
function slf:dialog/note/spear
return 1
