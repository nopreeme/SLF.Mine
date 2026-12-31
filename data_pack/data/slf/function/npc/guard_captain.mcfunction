# The Guard Captain: gives Clearing the Outskirts (5 Goblins), then The Brute Threat (2 Orcs). Main quests come first:
# The Serpent's Shadow ends here, and he gives The Rampant Forest Guardian.
execute if entity @s[tag=slf.wanderer,tag=!slf.dreamt,tag=!slf.first_survivor] run return run function slf:wanderer/refuse/guard_captain
execute if entity @s[tag=slf.first_survivor,tag=!slf.greeted_guard_captain] run function slf:wanderer/greet/guard_captain
execute if score @s slf.q.serpent matches 1 run return run function slf:quest/turn_in/serpent
execute if score @s slf.q.guardian matches 1 if score @s slf.q.snake matches 1 run return run function slf:quest/turn_in/guardian
execute if score @s slf.q.serpent matches 2 if score @s slf.q.guardian matches 0 run function slf:quest/turn_in/serpent_reoffer
execute if score @s slf.q.outskirts matches 1 if score @s slf.q.goblins matches 5.. run return run function slf:quest/turn_in/outskirts
execute if score @s slf.q.outskirts matches 1 run return run function slf:dialog/say/guard_captain_outskirts_1
execute if score @s slf.q.brute matches 1 if score @s slf.q.orcs matches 2.. run return run function slf:quest/turn_in/brute
execute if score @s slf.q.brute matches 1 run return run function slf:dialog/say/guard_captain_brute_1
# (the reminder of the snake comes last: his other quests are how a pioneer gets strong enough for it)
execute if score @s slf.q.guardian matches 1 if score @s slf.q.brute matches 2 run return run function slf:dialog/say/guard_captain_guardian_1
execute if score @s slf.q.brute matches 2 run return run function slf:dialog/say/guard_captain_brute_2
execute if score @s slf.q.outskirts matches 2 run return run function slf:npc/guard_captain_brute
function slf:dialog/offer/outskirts
