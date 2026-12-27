# City Guard Halvor: The Night Watch (the player's first sight of the Redcap Goblins); Red Hoods in the Reeds.
execute if score @s slf.q.reeds matches 1 if items entity @s container.* minecraft:written_book[minecraft:item_model="slf:tomic_journal"] run return run function slf:quest/reeds/show_halvor
execute if score @s slf.q.reeds matches 1 run return run function slf:dialog/say/halvor_reeds_1
execute if score @s slf.q.reeds matches 2 run return run function slf:quest/reeds/patrol
execute if score @s slf.q.reeds matches 3 if items entity @s container.* minecraft:black_banner run return run function slf:quest/turn_in/reeds
execute if score @s slf.q.reeds matches 3 run return run function slf:dialog/say/halvor_reeds_3
execute if score @s slf.q.watch matches 2 run return run function slf:quest/turn_in/watch
execute if score @s slf.q.watch matches 1 run return run function slf:dialog/say/halvor_watch_1
execute if score @s slf.q.watch matches 3 run return run function slf:dialog/say/halvor_watch_3
function slf:dialog/offer/watch
