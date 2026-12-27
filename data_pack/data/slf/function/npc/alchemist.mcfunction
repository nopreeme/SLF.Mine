# The Local Alchemist: step one of A Pioneer's Awakening.
execute if entity @s[tag=slf.wanderer,tag=!slf.dreamt,tag=!slf.first_survivor] run return run function slf:wanderer/refuse/alchemist
execute if entity @s[tag=slf.first_survivor,tag=!slf.greeted_alchemist] run function slf:wanderer/greet/alchemist
execute if score @s slf.q.awaken matches 1 run return run function slf:quest/step/alchemist
execute if score @s slf.q.awaken matches 2 run return run function slf:dialog/say/alchemist_awaken_2
function slf:dialog/say/alchemist_idle
