# Admin: a goblin camp where you stand (on level ground, 5 by 5 blocks free): a chest, and its goblins as soon as a player comes near.
#   /function slf:mob/camp/place          remove it with /function slf:mob/camp/remove
kill @e[type=minecraft:marker,tag=slf.camp,distance=..12]
execute align xyz run summon minecraft:marker ~0.5 ~ ~0.5 {Tags:["slf.camp","slf.camp_new"]}
execute as @e[type=minecraft:marker,tag=slf.camp_new,limit=1] at @s run function slf:mob/camp/ready
tag @e[tag=slf.camp_new] remove slf.camp_new
tellraw @s {"text":"Goblins camp here from now on.","color":"gold"}
