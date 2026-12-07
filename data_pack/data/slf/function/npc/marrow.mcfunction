# Innkeeper Marrow: A Soft Bed at Last (register your respawn here), and the end of Lysa's Antidote Run.
execute if score @s slf.q.antidote matches 1 if items entity @s container.* minecraft:paper[minecraft:item_model="slf:antidote_bundle"] run return run function slf:quest/turn_in/antidote
execute if score @s slf.q.bed matches 1 run return run tellraw @s ["",{"text":"[Innkeeper Marrow] ","color":"gold"},{"text":"Your room's upstairs. Lie down in the bed - that's what registers you here, love.","color":"white"}]
execute if score @s slf.q.bed matches 2 run return run tellraw @s ["",{"text":"[Innkeeper Marrow] ","color":"gold"},{"text":"Back again? Good. Every pioneer who stumbles through those doors poisoned makes me glad of the ones who register first.","color":"white"}]
function slf:dialog/offer/bed
