execute if entity @s[tag=slf.skill.spin_slash] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.spin_slash] run return fail
execute if entity @s[tag=slf.skill.rush_slash] run return run tellraw @s {"text":"You already know Rush Slash, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.mugen_renzan] run return run tellraw @s {"text":"You already know Mugen Renzan, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.juoumujin] run return run tellraw @s {"text":"You already know Jūō Mujin, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 6 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 6 run return fail
scoreboard players set @s slf.focus 6
scoreboard players set @s slf.focus_stat 1
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 600
execute if entity @s[tag=slf.was_swordsman] run scoreboard players set @s slf.threshold 100
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Spin Slash","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
