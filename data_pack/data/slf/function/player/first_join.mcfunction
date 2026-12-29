# Runs once for every player the pack has not seen before (tag slf.joined).
tag @s add slf.joined
scoreboard players set @s slf.leave 0
tellraw @s ["",{"text":"[SLF] ","color":"gold"},{"text":"Welcome to Shangri-La Frontier. Right-click the Status Crystal in slot 9 for your status window, or press the Quick Actions key (G). Or click: ","color":"yellow"},{"text":"[Status window]","color":"aqua","click_event":{"action":"run_command","command":"trigger slf.menu"},"hover_event":{"action":"show_text","value":"/trigger slf.menu"}}]
# A world with the white room (tools/gen_start.py): they choose there, in windows. Otherwise in chat.
execute if data storage slf:world spot.start unless entity @s[tag=slf.class_chosen] run return run function slf:start/enter
execute unless entity @s[tag=slf.class_chosen] run function slf:wanderer/origin_menu
execute unless entity @s[tag=slf.class_chosen] run function slf:class/select
