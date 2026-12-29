# As a player in the way of the charge, once a charge: attack + 6, and thrown back.
tag @s add slf.cs_struck
execute store result score #hit slf.scorp run attribute @n[tag=slf.cs_charge] minecraft:attack_damage base get
scoreboard players add #hit slf.scorp 6
execute store result storage slf:mob crystal.damage int 1 run scoreboard players get #hit slf.scorp
data modify storage slf:mob crystal.by set value "slf.cs_charge"
function slf:mob/crystal_scorpion/hurt with storage slf:mob crystal
execute at @s run playsound minecraft:entity.player.attack.knockback hostile @a ~ ~ ~ 2 0.6
