execute if entity @s[tag=slf.skill.rurusenbu] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.rurusenbu] run return fail
execute if entity @s[tag=slf.skill.hekaton_slash] run return run tellraw @s {"text":"You already know Hekaton Slash, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.spectrum_slash] run return run tellraw @s {"text":"You already know Spectrum Slash, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 18 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 18 run return fail
scoreboard players set @s slf.focus 18
scoreboard players set @s slf.focus_stat 1
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 1500
execute if entity @s[tag=slf.was_swordsman] run scoreboard players set @s slf.threshold 200
execute if entity @s[tag=slf.was_mercenary] run scoreboard players set @s slf.threshold 200
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Rurusenbu","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
