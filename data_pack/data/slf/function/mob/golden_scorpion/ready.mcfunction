# As a Golden Scorpion that may use a special attack. Hurt, it looks for the moon first; then: how near is its prey?
execute unless predicate slf:on_ground run return 0
execute store result score #max slf.gold run attribute @s minecraft:max_health get
execute store result score #now slf.gold run data get entity @s Health 2
execute if score @s slf.moon matches ..0 if score #now slf.gold <= #max slf.gold if predicate slf:night if predicate slf:sky run return run function slf:mob/golden_scorpion/rise
scoreboard players set #go slf.scorp 0
execute on target if entity @s[distance=..22,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.scorp 1
execute on target if entity @s[distance=..6,gamemode=!creative,gamemode=!spectator] run scoreboard players set #go slf.scorp 2
execute if score #go slf.scorp matches 0 run return 0
scoreboard players set #near slf.scorp 0
execute positioned ~-23 ~-2.5 ~-23 on target if entity @s[dx=46,dy=5,dz=46] run scoreboard players set #near slf.scorp 1
execute if score #near slf.scorp matches 0 run return 0
# without its stinger only the charge is left; near by it uses its claws
execute if score #go slf.scorp matches 2 if entity @s[tag=slf.gs_broken] run return 0
execute store result score #roll slf.scorp run random value 1..2
execute if entity @s[tag=slf.gs_broken] run scoreboard players set #roll slf.scorp 1
data merge entity @s {NoAI:1b,Motion:[0d,0d,0d]}
playsound minecraft:block.amethyst_block.resonate hostile @a ~ ~ ~ 3 0.7
execute if score #roll slf.scorp matches 2 if score #go slf.scorp matches 2 run tag @s add slf.gs_wide
execute if score #roll slf.scorp matches 2 run tag @s add slf.gs_spray
execute if score #roll slf.scorp matches 2 run return run scoreboard players set @s slf.scorp 200
execute if score #go slf.scorp matches 1 run tag @s add slf.cs_brace
execute if score #go slf.scorp matches 1 run return run scoreboard players set @s slf.scorp 1
tag @s add slf.cs_stab
scoreboard players set @s slf.scorp 100
