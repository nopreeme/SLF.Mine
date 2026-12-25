# Every tick while any mob body exists (skills/tick). A body is the 3D model riding an invisible mob (mob/body/bunny, frog, goblin,
# redcap, orc).
# Goblins are made of several, one per moving part (mob/rig): the main one is slf.mob_body, the others slf.mob_bone.
# A body whose mob has died is no longer riding anything: remove it.
kill @e[tag=slf.mob_body,predicate=!slf:has_vehicle]
kill @e[tag=slf.mob_bone,predicate=!slf:has_vehicle]
# Face the way the mob faces (a riding display does not turn by itself). Goblins do so in mob/rig.
execute as @e[tag=slf.mob_body,tag=!slf.rig] on vehicle rotated as @s on passengers run rotate @s ~ 0
# Leaping pose while the mob is off the ground, standing pose once it lands.
execute as @e[tag=slf.mob_body,tag=!slf.leaping,tag=!slf.walker,tag=!slf.rig] on vehicle unless predicate slf:on_ground on passengers run function slf:mob/body/leap
execute as @e[tag=slf.mob_body,tag=slf.leaping] on vehicle if predicate slf:on_ground on passengers run function slf:mob/body/land
# Goblins move every 2 ticks (mob/rig), only near a player: each one costs about 0.4 ms a tick in a fight; the others on two legs change pose every 4.
scoreboard players add #clock slf.pose 1
execute if score #clock slf.pose matches 2 as @e[tag=slf.rig,tag=slf.body_goblin] at @s if entity @a[distance=..48] run function slf:mob/rig/goblin/tick
execute if score #clock slf.pose matches 4 as @e[tag=slf.rig,tag=slf.body_goblin] at @s if entity @a[distance=..48] run function slf:mob/rig/goblin/tick
execute if score #clock slf.pose matches 4.. as @e[tag=slf.walker] run function slf:mob/body/step
execute if score #clock slf.pose matches 4.. run scoreboard players set #clock slf.pose 0
