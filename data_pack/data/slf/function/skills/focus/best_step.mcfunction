execute if entity @s[tag=slf.skill.best_step] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.best_step] run return fail
execute if entity @s[tag=slf.skill.moon_jumper] run return run tellraw @s {"text":"You already know Moon Jumper, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.skywalker] run return run tellraw @s {"text":"You already know Skywalker, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.flit_float] run return run tellraw @s {"text":"You already know Flit Float, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.hermes_boots] run return run tellraw @s {"text":"You already know Hermes Boots, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.dione_assistance] run return run tellraw @s {"text":"You already know Dione's Assistance, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 17 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 17 run return fail
scoreboard players set @s slf.focus 17
scoreboard players set @s slf.focus_stat 2
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 500
execute if entity @s[tag=slf.was_thief] run scoreboard players set @s slf.threshold 100
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Best Step","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
