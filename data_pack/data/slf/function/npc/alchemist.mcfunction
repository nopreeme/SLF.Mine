# The Local Alchemist: step one of A Pioneer's Awakening, and a small shop (potions, a shield; no antidotes on this side of the bridge).
execute if entity @s[tag=slf.wanderer,tag=!slf.dreamt,tag=!slf.first_survivor] run return run function slf:wanderer/refuse/alchemist
execute if entity @s[tag=slf.first_survivor,tag=!slf.greeted_alchemist] run function slf:wanderer/greet/alchemist
execute if score @s slf.q.awaken matches 1 run return run function slf:quest/step/alchemist
execute if score @s slf.q.awaken matches 2 run function slf:dialog/say/alchemist_awaken_2
execute unless score @s slf.q.awaken matches 2 run function slf:dialog/say/alchemist_idle
function slf:dialog/note/shop_alchemist
