# Admin: how many times all EXP counts in this world, from kills and quests alike. 1 is how the pack is meant to be in the long run.
#   /function slf:admin/exp_rate {n:15}
$scoreboard players set #exp_rate slf.exp_seen $(n)
execute if score #exp_rate slf.exp_seen matches ..0 run scoreboard players set #exp_rate slf.exp_seen 1
tellraw @s ["",{"text":"All EXP now counts ","color":"gold"},{"score":{"name":"#exp_rate","objective":"slf.exp_seen"},"color":"white"},{"text":" times.","color":"gold"}]
