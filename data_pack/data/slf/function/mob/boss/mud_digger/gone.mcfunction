# Every tick once the Mud Digger is dead (or gone): its body falls on its side, then bursts into light.
scoreboard players add #digger slf.pose 1
execute if score #digger slf.pose matches 2.. as @e[tag=slf.main_mud_digger,limit=1] at @s run function slf:mob/boss/mud_digger/fall
