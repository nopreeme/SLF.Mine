# Every 2 ticks as the body's main bone: picks the animation (mob/rig/ctarnidd). slf.frame: how many ticks into it. slf.pose:
#   0 floating, 1 swimming, 2 casting its beam, 7 dying (gone)
# An elder guardian's beam strikes about 68 ticks after it has picked its prey, and then it lets go of it: the hands gather the light all
# that time and are thrust out as it strikes. Once they are, the movement is finished; if the prey gets away before, it stops.
scoreboard players set #ctarnidd slf.pose 0
scoreboard players set #do slf.pose 0
execute as @e[tag=slf.boss_ctarnidd,limit=1] if predicate slf:walking run scoreboard players set #do slf.pose 1
execute as @e[tag=slf.boss_ctarnidd,limit=1] on target run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 64..81 run scoreboard players set #do slf.pose 2
execute if score @s slf.pose matches 2 if score @s slf.frame matches 82.. run scoreboard players set @s slf.frame 0
execute unless score @s slf.pose = #do slf.pose run scoreboard players set @s slf.frame 0
scoreboard players operation @s slf.pose = #do slf.pose
execute if score @s slf.pose matches 2 if score @s slf.frame matches 0 at @s run playsound minecraft:block.beacon.activate hostile @a[distance=..48] ~ ~ ~ 1.5 0.5
execute if score @s slf.pose matches 2 if score @s slf.frame matches 0 at @s rotated ~ 0 run function slf:vfx/ctarnidd_charge
execute if score @s slf.pose matches 2 if score @s slf.frame matches 34 at @s rotated ~ 0 run function slf:vfx/ctarnidd_charge
execute if score @s slf.pose matches 2 if score @s slf.frame matches 10..66 at @s rotated ~ 0 run particle minecraft:dust{color:[0.62,0.45,1.0],scale:1.6} ^ ^2.6 ^2.2 0.3 0.3 0.3 0 3
execute if score @s slf.pose matches 2 if score @s slf.frame matches 68 at @s run function slf:mob/boss/ctarnidd/release
execute if score @s slf.pose matches 0 if score @s slf.frame matches 0 at @s run playsound minecraft:entity.elder_guardian.ambient hostile @a[distance=..48] ~ ~ ~ 1.5 0.6
execute if score @s slf.pose matches 0 run return run function slf:mob/rig/ctarnidd/idle
execute if score @s slf.pose matches 1 run return run function slf:mob/rig/ctarnidd/walk
execute if score @s slf.pose matches 2 run return run function slf:mob/rig/ctarnidd/attack
