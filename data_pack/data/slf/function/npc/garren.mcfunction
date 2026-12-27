# Garren, Secondil's armorer: his quests (npc/garren_talk), then his shop.
function slf:npc/garren_talk
execute if entity @s[tag=slf.garren_customer] run function slf:dialog/note/shop_garren
