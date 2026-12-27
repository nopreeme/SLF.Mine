# Innkeeper Marrow: A Soft Bed at Last (register your respawn here), and the end of Lysa's Antidote Run.
execute if score @s slf.q.antidote matches 1 if items entity @s container.* minecraft:paper[minecraft:item_model="slf:antidote_bundle"] run return run function slf:quest/turn_in/antidote
execute if score @s slf.q.bed matches 1 run return run function slf:dialog/say/marrow_bed_1
execute if score @s slf.q.bed matches 2 run return run function slf:dialog/say/marrow_bed_2
function slf:dialog/offer/bed
