# As a Golden Scorpion spraying poison, at it. From afar one shot at its prey's feet, from near (slf.gs_wide) a wide spray before it.
scoreboard players add @s slf.scorp 1
execute if score @s slf.scorp matches ..206 facing entity @p[gamemode=!creative,gamemode=!spectator,distance=..28] feet run rotate @s ~ 0
execute if score @s slf.scorp matches 206 if entity @s[tag=!slf.gs_wide] at @p[gamemode=!creative,gamemode=!spectator,distance=..28] run function slf:fx/acid_shot_warn
execute if score @s slf.scorp matches 206 if entity @s[tag=slf.gs_wide] at @s positioned ^ ^ ^5 run function slf:fx/acid_wide_warn
execute if score @s slf.scorp matches 218..221 run function slf:mob/golden_scorpion/jet
execute if score @s slf.scorp matches 220 if entity @s[tag=!slf.gs_wide] at @n[tag=slf.fx_acid_shot_warn,distance=..40] run function slf:mob/golden_scorpion/shot
execute if score @s slf.scorp matches 220 if entity @s[tag=slf.gs_wide] at @n[tag=slf.fx_acid_wide_warn,distance=..40] run function slf:mob/golden_scorpion/wide
execute if score @s slf.scorp matches 240.. run function slf:mob/golden_scorpion/recover
