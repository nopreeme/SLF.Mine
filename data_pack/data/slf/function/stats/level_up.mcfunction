# Called when a player's exp meets the current level threshold
# Increments level, spends the EXP requirement (surplus carries over), awards stat points (5 a level, +50 at 99, 10 a level above 99)
# The LEVEL UP banner: remembers the level it counts up from (tools/gen_ui.py, slf:ui/fanfare/*)
function slf:ui/fanfare/note_level_up
scoreboard players add @s slf.level 1
scoreboard players operation @s slf.exp -= @s slf.exp_next
execute if score @s slf.exp matches ..-1 run scoreboard players set @s slf.exp 0
# Stat points as in the series: 5 a level up to 99, a 50-point bonus on reaching 99, 10 a level above 99
execute if score @s slf.level matches ..99 run scoreboard players add @s slf.sp_points 5
execute if score @s slf.level matches 99 run scoreboard players add @s slf.sp_points 50
execute if score @s slf.level matches 100.. run scoreboard players add @s slf.sp_points 10

tellraw @s ["",{"text":"Level Up! ","color":"gold","bold":true},{"text":"Now level ","color":"yellow"},{"score":{"name":"@s","objective":"slf.level"},"color":"white"},{"text":".","color":"yellow"}]
execute if score @s slf.level matches ..98 run tellraw @s ["",{"text":" +5 stat points ","color":"green"},{"text":"[Spend]","color":"green","click_event":{"action":"run_command","command":"/trigger slf.menu set 4"},"hover_event":{"action":"show_text","value":"Open your stats"}}]
execute if score @s slf.level matches 99 run tellraw @s ["",{"text":" +55 stat points (the level 99 bonus) ","color":"green"},{"text":"[Spend]","color":"green","click_event":{"action":"run_command","command":"/trigger slf.menu set 4"},"hover_event":{"action":"show_text","value":"Open your stats"}}]
execute if score @s slf.level matches 100.. run tellraw @s ["",{"text":" +10 stat points ","color":"green"},{"text":"[Spend]","color":"green","click_event":{"action":"run_command","command":"/trigger slf.menu set 4"},"hover_event":{"action":"show_text","value":"Open your stats"}}]

# Cap at 99 until awakened, 150 after
execute unless score @s slf.awakened matches 1 if score @s slf.level matches 99.. run scoreboard players set @s slf.level 99
execute if score @s slf.level matches 150.. run scoreboard players set @s slf.level 150
playsound minecraft:entity.player.levelup player @s
# Canon rule (wiki p. 1): Skills only evolve at the moment the player levels up.
function slf:combat/canon_evolve_on_levelup
