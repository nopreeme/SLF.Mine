# As a Crystal Scorpion that may use a special attack: how near is its prey, and is it at about its own height?
scoreboard players set #go slf.scorp 0
execute on target if entity @s[distance=..16,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.scorp 1
execute on target if entity @s[distance=..5,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.scorp 2
execute if score #go slf.scorp matches 0 run return 0
scoreboard players set #near slf.scorp 0
execute positioned ~-17 ~-2.5 ~-17 on target if entity @s[dx=34,dy=4,dz=34] run scoreboard players set #near slf.scorp 1
execute if score #near slf.scorp matches 0 run return 0
execute unless predicate slf:on_ground run return 0
# from here until it recovers it is moved by these functions, not by the hoglin's own mind
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
execute if score #go slf.scorp matches 1 run scoreboard players set @s slf.scorp 1
execute if score #go slf.scorp matches 1 run tag @s add slf.cs_brace
execute if score #go slf.scorp matches 2 run scoreboard players set @s slf.scorp 100
execute if score #go slf.scorp matches 2 run tag @s add slf.cs_stab
playsound minecraft:block.amethyst_block.resonate hostile @a ~ ~ ~ 3 0.5
