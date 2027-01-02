execute if entity @s[tag=slf.skill.guardian_heart] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.guardian_heart] run return fail
execute if entity @s[tag=slf.skill.spirit_of_guardian] run return run tellraw @s {"text":"You already know Spirit of Guardian, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 8 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 8 run return fail
scoreboard players set @s slf.focus 8
scoreboard players set @s slf.focus_stat 4
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 1000
execute if entity @s[tag=slf.was_priest] run scoreboard players set @s slf.threshold 100
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Guardian Heart","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
