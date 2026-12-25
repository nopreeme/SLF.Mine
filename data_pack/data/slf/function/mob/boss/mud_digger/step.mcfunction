# Runs as the Mud Digger every tick: picks the pose of its model. slf.pose says where it is: 0 standing (or underground);
# 1-20 walking (step, stand, other step, stand); 101-120 its prey within 5 blocks, jaws open for half of every second.
scoreboard players set #do slf.pose 0
execute unless entity @s[tag=slf.dug] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute unless entity @s[tag=slf.dug] on target if entity @s[distance=..5] run scoreboard players set #do slf.pose 2
execute if score #do slf.pose matches 0 if score @s slf.pose matches 0 run return 0
execute if score #do slf.pose matches 0 run scoreboard players set @s slf.pose 0
execute if score #do slf.pose matches 1 unless score @s slf.pose matches 1..19 run scoreboard players set @s slf.pose 0
execute if score #do slf.pose matches 2 unless score @s slf.pose matches 101..119 run scoreboard players set @s slf.pose 100
execute unless score #do slf.pose matches 0 run scoreboard players add @s slf.pose 1
execute if score @s slf.pose matches 0 run return run function slf:mob/boss/mud_digger/pose {pose:""}
execute if score @s slf.pose matches 1 run return run function slf:mob/boss/mud_digger/pose {pose:"_a"}
execute if score @s slf.pose matches 11 run return run function slf:mob/boss/mud_digger/pose {pose:"_b"}
execute if score @s slf.pose matches 101 run return run function slf:mob/boss/mud_digger/pose {pose:"_bite"}
execute if score @s slf.pose matches 6 run function slf:mob/boss/mud_digger/pose {pose:""}
execute if score @s slf.pose matches 16 run function slf:mob/boss/mud_digger/pose {pose:""}
execute if score @s slf.pose matches 111 run function slf:mob/boss/mud_digger/pose {pose:""}
