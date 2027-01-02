execute if entity @s[tag=slf.skill.tap_step] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.tap_step] run return fail
execute if entity @s[tag=slf.skill.slide_step] run return run tellraw @s {"text":"You already know Slide Step, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.slide_move] run return run tellraw @s {"text":"You already know Slide Move, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.skate_foot] run return run tellraw @s {"text":"You already know Skate Foot, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.drift_step] run return run tellraw @s {"text":"You already know Drift Step, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.formula_drift] run return run tellraw @s {"text":"You already know Formula Drift, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.limit_over_accel] run return run tellraw @s {"text":"You already know Limit Over Accel, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.limit_break_race] run return run tellraw @s {"text":"You already know Limit Break Race, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 7 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 7 run return fail
scoreboard players set @s slf.focus 7
scoreboard players set @s slf.focus_stat 3
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 500
execute if entity @s[tag=slf.was_thief] run scoreboard players set @s slf.threshold 150
execute if entity @s[tag=slf.was_master_thief] run scoreboard players set @s slf.threshold 100
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Tap Step","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
