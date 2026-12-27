# Emul's quest, Every Magician Needs a Book (npc/emul calls this until it is done).
execute unless score @s slf.q.book matches 1.. run return run function slf:dialog/offer/book
function slf:quest/turn_in/book
