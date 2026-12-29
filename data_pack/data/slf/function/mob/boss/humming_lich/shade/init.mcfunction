# Macro (weapon), runs as the freshly summoned husk: one of the Humming Lich's other bodies. 60 health of its own; whatever it loses, the
# Lich loses too (shade/tick). The one with the bow stays where it is and shoots.
tag @s add slf.lich_shade
tag @s add slf.seen
tag @s add slf.flash_mob
$tag @s add slf.ls_$(weapon)
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,CanPickUpLoot:0b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f,offhand:0.0f}}
item replace entity @s weapon.mainhand with minecraft:air
item replace entity @s armor.head with minecraft:paper[minecraft:item_model="slf:nothing",minecraft:enchantments={"slf:miasma_body":1}]
effect give @s minecraft:invisibility infinite 0 true
attribute @s minecraft:scale base set 1.35
attribute @s minecraft:max_health base set 60
attribute @s minecraft:attack_damage base set 7
attribute @s minecraft:movement_speed base set 0.25
attribute @s minecraft:follow_range base set 40
attribute @s minecraft:step_height base set 1.1
attribute @s minecraft:spawn_reinforcements base set 0
attribute @s minecraft:knockback_resistance base set 0.5
data modify entity @s Health set value 60f
scoreboard players set @s slf.hp_was 600
execute store result score @s slf.timer run random value 0..30
execute if entity @s[tag=slf.ls_bow] run attribute @s minecraft:movement_speed base set 0
function slf:mob/rig/humming_lich_shade/body
$execute on passengers unless entity @s[tag=slf.bone_$(weapon)] if entity @s[tag=!slf.mob_body,tag=!slf.bone_head,tag=!slf.bone_arm,tag=!slf.bone_arm_m] run kill @s
