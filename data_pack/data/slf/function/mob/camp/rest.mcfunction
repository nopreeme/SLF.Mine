# As a beaten camp's marker, at it: after 20 minutes, once nobody is within 40 blocks, there are goblins here again.
execute if entity @a[distance=..40] run return 0
execute store result score #now slf.camp_t run time query gametime
scoreboard players operation #now slf.camp_t -= @s slf.camp_t
execute if score #now slf.camp_t matches 24000.. run function slf:mob/camp/ready
