# As a player in the poison: attack + #more slf.gold, Poison II for 4 seconds, and every piece of armour loses 5% of its durability.
execute store result score #hit slf.scorp run attribute @n[tag=slf.gs_spray] minecraft:attack_damage base get
scoreboard players operation #hit slf.scorp += #more slf.gold
execute store result storage slf:mob crystal.damage int 1 run scoreboard players get #hit slf.scorp
data modify storage slf:mob crystal.by set value "slf.gs_spray"
function slf:mob/crystal_scorpion/hurt with storage slf:mob crystal
effect give @s minecraft:poison 4 1
execute if items entity @s armor.head *[minecraft:max_damage] run item modify entity @s armor.head slf:mob/corrode
execute if items entity @s armor.chest *[minecraft:max_damage] run item modify entity @s armor.chest slf:mob/corrode
execute if items entity @s armor.legs *[minecraft:max_damage] run item modify entity @s armor.legs slf:mob/corrode
execute if items entity @s armor.feet *[minecraft:max_damage] run item modify entity @s armor.feet slf:mob/corrode
