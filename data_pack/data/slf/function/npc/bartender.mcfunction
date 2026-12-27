# The Bartender: the end of Bar Talk, and the bar's shop.
execute if score @s slf.q.bar matches 4 run function slf:npc/bartender_ask
execute unless score @s slf.q.bar matches 4 run function slf:dialog/say/bartender_idle
scoreboard players enable @s slf.shop
function slf:dialog/note/wares_bartender
