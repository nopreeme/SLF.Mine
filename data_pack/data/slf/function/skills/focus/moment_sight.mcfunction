execute if entity @s[tag=slf.skill.moment_sight] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.moment_sight] run return fail
execute if entity @s[tag=slf.skill.quantum_gaze] run return run tellraw @s {"text":"You already know Quantum Gaze, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.chronotachysia] run return run tellraw @s {"text":"You already know Chronotachysia, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 27 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 27 run return fail
scoreboard players set @s slf.focus 27
scoreboard players set @s slf.focus_stat 3
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 2000
execute if entity @s[tag=slf.was_magician] run scoreboard players set @s slf.threshold 300
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Moment Sight","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
