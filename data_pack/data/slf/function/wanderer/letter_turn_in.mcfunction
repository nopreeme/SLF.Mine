clear @s minecraft:paper[minecraft:item_model="slf:sealed_letter"] 1
scoreboard players set @s slf.q.letter 2
scoreboard players add @s slf.exp 250
scoreboard players add @s slf.mahni 100
tag @s add slf.trusted_of_garren
function slf:give/fresh_baked_bread
function slf:dialog/say/letter_end_1
function slf:dialog/say/letter_end_2
function slf:dialog/done/letter
