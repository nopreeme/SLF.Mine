# As a player who has just pressed sneak. While sprinting that is a dash: 25 stamina, three times the speed for 5 ticks, the way they are running.
tag @s add slf.sneaks
execute unless predicate slf:sprinting run return 0
execute if entity @s[tag=slf.winded] run return 0
execute if score @s slf.dash matches 1.. run return 0
execute if score @s slf.stm matches ..24 run return run function slf:ui/notice/winded
scoreboard players remove @s slf.stm 25
scoreboard players set @s slf.stm_w 20
scoreboard players set @s slf.dash 5
attribute @s minecraft:movement_speed modifier add slf:dash 2 add_multiplied_total
attribute @s minecraft:sneaking_speed modifier add slf:dash 1 add_value
playsound minecraft:entity.breeze.jump player @a ~ ~ ~ 0.5 1.6
particle minecraft:cloud ~ ~0.2 ~ 0.25 0.05 0.25 0.03 8
function slf:stamina/empty
