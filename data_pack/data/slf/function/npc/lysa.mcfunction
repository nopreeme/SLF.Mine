# Lysa the Florist: Antidote Run, and a shop (antidotes, health potions).
execute if score @s slf.q.antidote matches 0 run function slf:npc/lysa_offer
execute if score @s slf.q.antidote matches 1 run function slf:dialog/say/lysa_antidote_1
execute if score @s slf.q.antidote matches 2 run function slf:dialog/say/lysa_antidote_2
function slf:dialog/note/shop_lysa
