# As a camp's marker, at it: nobody is here yet, and its chest is shut. It holds nothing until the camp is beaten, so breaking it is no use.
#   slf.camp: 0 empty, waiting for a player; 1 the goblins are out; 2 beaten (slf.camp_t: when, in game time)
scoreboard players set @s slf.camp 0
setblock ~ ~ ~ minecraft:air
setblock ~ ~ ~ minecraft:chest{CustomName:{"text":"Goblins' Loot"},lock:{components:{"minecraft:custom_data":{slf:{item:"goblin_key"}}}}}
