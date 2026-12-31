# Admin: whoever is within 8 blocks of this spot recovers fast (town/inn/rest). Put it in the middle of an inn's room; a long room takes two.
execute if entity @e[type=minecraft:marker,tag=slf.inn,distance=..3] run return fail
summon minecraft:marker ~ ~ ~ {Tags:["slf.inn"]}
tellraw @s {"text":"Travellers can rest here now.","color":"gold"}
