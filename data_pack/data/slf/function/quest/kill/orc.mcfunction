# Reward of advancement slf:quest/orc_kill: counts toward the active quest.
advancement revoke @s only slf:quest/orc_kill
execute unless score @s slf.q.brute matches 1 run return 0
scoreboard players add @s slf.q.orcs 1
function slf:ui/notice/orcs
execute if score @s slf.q.orcs matches 2 run tellraw @s {"text":" Quest objective done: report to the Guard Captain.","color":"yellow"}
