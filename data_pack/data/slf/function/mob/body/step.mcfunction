# Every 4 ticks (mob/body/tick) as the body of a mob on two legs (Redcap Goblins, orcs): picks its pose. slf.pose says where it is:
# 0 standing; 1-4 walking (step, stand, other step, stand); 11-15 fighting, one swing a second like the zombie inside
# (weapon up, then down).
scoreboard players set #do slf.pose 0
execute on vehicle if predicate slf:walking run scoreboard players set #do slf.pose 1
execute on vehicle at @s on target if entity @s[distance=..3] run scoreboard players set #do slf.pose 2
execute if score #do slf.pose matches 0 if score @s slf.pose matches 0 run return 0
execute if score #do slf.pose matches 0 run scoreboard players set @s slf.pose 0
execute if score #do slf.pose matches 1 unless score @s slf.pose matches 1..3 run scoreboard players set @s slf.pose 0
execute if score #do slf.pose matches 1 run scoreboard players add @s slf.pose 1
execute if score #do slf.pose matches 2 unless score @s slf.pose matches 11..14 run scoreboard players set @s slf.pose 10
execute if score #do slf.pose matches 2 run scoreboard players add @s slf.pose 1
execute if score @s slf.pose matches 0 run return run function slf:mob/body/pose {pose:""}
execute if score @s slf.pose matches 1 run return run function slf:mob/body/pose {pose:"_a"}
execute if score @s slf.pose matches 3 run return run function slf:mob/body/pose {pose:"_b"}
execute if score @s slf.pose matches 2..4 run return run function slf:mob/body/pose {pose:""}
execute if score @s slf.pose matches 11 run return run function slf:mob/body/pose {pose:"_raise"}
execute if score @s slf.pose matches 14 run function slf:mob/body/pose {pose:"_strike"}
