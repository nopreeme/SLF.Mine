execute if entity @s[tag=slf.skill.oppression_kick] run tellraw @s {"text":"You already know this skill!","color":"red"}
execute if entity @s[tag=slf.skill.oppression_kick] run return fail
execute if score @s slf.focus matches 34 run tellraw @s {"text":"Already focusing this skill.","color":"yellow"}
execute if score @s slf.focus matches 34 run return fail
scoreboard players set @s slf.focus 34
scoreboard players set @s slf.focus_stat 1
scoreboard players set @s slf.sp 0
scoreboard players set @s slf.threshold 1000
execute if entity @s[tag=slf.was_thief] run scoreboard players set @s slf.threshold 150
execute if entity @s[tag=slf.was_brawler] run scoreboard players set @s slf.threshold 150
function slf:skills/apply_tec
tellraw @s ["",{"text":"Focusing: ","color":"gray"},{"text":"Oppression Kick","color":"gold"},{"text":" [0/","color":"dark_gray"},{"score":{"name":"@s","objective":"slf.threshold"}},{"text":"]","color":"dark_gray"}]
