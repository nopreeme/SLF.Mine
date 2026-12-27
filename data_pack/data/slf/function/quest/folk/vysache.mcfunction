# Vysache's quest, Someone Stronger (npc/vysache calls this until it is done). mask/vorpal_kill_check sees the win.
execute unless score @s slf.q.soul matches 1.. run return run function slf:dialog/offer/soul
execute if score @s slf.q.soul matches 1 run return run function slf:dialog/say/soul_wait
function slf:quest/turn_in/soul
