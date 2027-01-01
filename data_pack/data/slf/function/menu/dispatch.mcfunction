# Runs as a player who used /trigger slf.menu. Triggers work without OP, unlike /function.
scoreboard players operation #id slf.tmp = @s slf.menu
scoreboard players reset @s slf.menu
# These answer in chat, so the window has to go
execute if score #id slf.tmp matches 5..9 unless score #id slf.tmp matches 7 run dialog clear @s
execute if score #id slf.tmp matches 2 run dialog clear @s
execute if score #id slf.tmp matches 21..22 run dialog clear @s
execute if score #id slf.tmp matches 1 run return run function slf:menu/window
execute if score #id slf.tmp matches 2 run return run function slf:class/select
execute if score #id slf.tmp matches 3 run return run function slf:menu/skills/learn
execute if score #id slf.tmp matches 4 run return run function slf:menu/stats/window
execute if score #id slf.tmp matches 5 run return run function slf:class/evolve
execute if score #id slf.tmp matches 6 run return run function slf:altar/guide
execute if score #id slf.tmp matches 7 run return run function slf:menu/window
execute if score #id slf.tmp matches 8 run return run function slf:skills/tantrum_toggle
execute if score #id slf.tmp matches 9 run return run function slf:menu/toggle_hud
execute if score #id slf.tmp matches 10 run return run function slf:menu/quests/window
execute if score #id slf.tmp matches 11 run return run function slf:fist/window
execute if score #id slf.tmp matches 12..19 run return run function slf:fist/choose
execute if score #id slf.tmp matches 20 run return run function slf:menu/skills/canon
execute if score #id slf.tmp matches 21 run return run function slf:prune/open
execute if score #id slf.tmp matches 22 run return run function slf:scrolls/open
function slf:menu/window
