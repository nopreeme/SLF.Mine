# Every tick as each Crystal Scorpion, at it (skills/tick). Hidden, it waits. Awake, slf.scorp counts:
#   below 0   it fights like any mob, with its claws; the next special attack is that many ticks away
#   0         ready: prey within 5 blocks gets the sting, prey within 16 the charge
#   1-20      claws up, turning with its prey until tick 16: the warning
#   21-38     charges straight ahead, 0.9 blocks a tick (16 blocks)
#   100-120   draws its sting far back; from tick 106 a ring on the ground shows where it will land
#   121-150   the sting is stuck in the ground: it can't move, and its shell is open there, so no armour
execute if entity @s[tag=slf.cs_sleep] run return run function slf:mob/crystal_scorpion/doze
execute if score @s slf.hurt matches 9 run playsound minecraft:block.amethyst_block.break hostile @a ~ ~ ~ 1.5 0.6
execute if score @s slf.scorp matches ..-1 run return run scoreboard players add @s slf.scorp 1
execute if score @s slf.scorp matches 0 run return run function slf:mob/crystal_scorpion/ready
scoreboard players add @s slf.scorp 1
execute if score @s slf.scorp matches 2..20 run return run function slf:mob/crystal_scorpion/brace
execute if score @s slf.scorp matches 21..38 run return run function slf:mob/crystal_scorpion/charge
execute if score @s slf.scorp matches 39 run return run function slf:mob/crystal_scorpion/recover
execute if score @s slf.scorp matches 101..120 run return run function slf:mob/crystal_scorpion/aim
execute if score @s slf.scorp matches 121..150 run return run function slf:mob/ground_sheep/fall
execute if score @s slf.scorp matches 151.. run function slf:mob/crystal_scorpion/recover
