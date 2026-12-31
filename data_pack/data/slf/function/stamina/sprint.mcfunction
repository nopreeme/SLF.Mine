# As a sprinting player: 1 stamina every 4 ticks, so a full bar lasts 20 seconds. It waits a second before it comes back.
scoreboard players set @s slf.stm_w 20
execute if score @s slf.stm_f matches 0.. run scoreboard players set @s slf.stm_f 0
scoreboard players remove @s slf.stm_f 1
execute if score @s slf.stm_f matches -3.. run return 0
scoreboard players set @s slf.stm_f 0
scoreboard players remove @s slf.stm 1
function slf:stamina/empty
