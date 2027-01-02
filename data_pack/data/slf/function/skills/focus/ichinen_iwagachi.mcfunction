execute if entity @s[tag=slf.skill.ichinen_iwagachi] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.ichinen_iwagachi] run return fail
execute if entity @s[tag=slf.skill.eiketsu_tensei] run return run tellraw @s {"text":"You already know Eiketsu Tensei, which comes after this skill.","color":"yellow"}
execute if entity @s[tag=slf.skill.shining_sting] run return run tellraw @s {"text":"You already know Shining Sting, which comes after this skill.","color":"yellow"}
execute if score @s slf.focus matches 19 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 19 run return fail
scoreboard players set @s slf.focus 19
scoreboard players set @s slf.focus_stat 1
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 1500
execute if entity @s[tag=slf.was_thief] run scoreboard players set @s slf.threshold 200
execute if entity @s[tag=slf.was_swordsman] run scoreboard players set @s slf.threshold 300
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Ichinen Iwagachi","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
