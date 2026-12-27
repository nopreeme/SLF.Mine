# Garren makes the Ravenous Serpent Spear (quest/garren/spear has checked the materials): a Ravenous Fang, two
# Devourer's Scales, a Python White Hair and 100 Mahni.
clear @s minecraft:paper[minecraft:item_model="slf:ravenous_fang"] 1
clear @s minecraft:paper[minecraft:item_model="slf:devourers_scale"] 2
clear @s minecraft:paper[minecraft:item_model="slf:python_white_hair"] 1
scoreboard players remove @s slf.mahni 100
function slf:give/ravenous_serpent_spear
function slf:dialog/say/spear_made
function slf:dialog/done/spear
playsound minecraft:block.anvil.use player @s ~ ~ ~ 0.8 1
return 1
