# Every tick as each Golden Scorpion, at it (skills/tick). slf.scorp counts as for a Crystal Scorpion (mob/crystal_scorpion/tick):
# below 0 the claws, 0 ready, 1-38 the charge, 100-150 the sting. Its own:
#   200-240   sprays poison: at 206 a ring shows where, at 220 it lands
#   300-500   stands still in the moonlight and heals, until someone hits it
# slf.moon: ticks until it may heal again. slf.gold: how much more its stuck stinger can take.
execute if score @s slf.moon matches 1.. run scoreboard players remove @s slf.moon 1
execute if entity @s[tag=slf.gs_bask] run return run function slf:mob/golden_scorpion/bask
execute if entity @s[tag=slf.gs_spray] run return run function slf:mob/golden_scorpion/spray
execute if score @s slf.scorp matches 0 run return run function slf:mob/golden_scorpion/ready
execute if score @s slf.scorp matches 100..119 run return run function slf:mob/golden_scorpion/aim
execute if score @s slf.scorp matches 120..149 run function slf:mob/golden_scorpion/stuck
# it charges faster than a Crystal Scorpion, and further
execute if score @s slf.scorp matches 22..30 run function slf:mob/crystal_scorpion/charge
execute at @s run function slf:mob/crystal_scorpion/tick
