# Runs as the freshly summoned husk: the Humming Lich's invisible, silent hitbox. What players see is a 3D body in seven moving parts
# that follows it (tools/ref_models/humming_lich.json).
# From the series: the area boss of the Canyon of the Ancient Souls and the source of its miasma. Blows that are not holy hardly hurt
# it (enchantment slf:miasma_body); it curses whoever its miasma touches; it splits into seven bodies, each with another weapon,
# that share one health. Its strength is low for its place: the curses are what kills. (The numbers are ours.)
tag @s add slf.mob
tag @s add slf.area_boss
tag @s add slf.humming_lich
tag @s add slf.boss_humming_lich
tag @s add slf.boss_new
tag @s add slf.seen
tag @s add slf.flash_mob
scoreboard players set @s slf.mob_level 50
scoreboard players set @s slf.timer 4
scoreboard players set @s slf.frame 0
data merge entity @s {IsBaby:0b,CanBreakDoors:0b,CanPickUpLoot:0b,Silent:1b,PersistenceRequired:1b,CustomNameVisible:1b,DeathLootTable:"slf:humming_lich_drops",drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f,offhand:0.0f}}
item replace entity @s weapon.mainhand with minecraft:air
item replace entity @s armor.head with minecraft:paper[minecraft:item_model="slf:nothing",minecraft:enchantments={"slf:miasma_body":1}]
effect give @s minecraft:invisibility infinite 0 true
attribute @s minecraft:scale base set 1.7
attribute @s minecraft:knockback_resistance base set 1
attribute @s minecraft:follow_range base set 40
attribute @s minecraft:movement_speed base set 0.27
attribute @s minecraft:step_height base set 1.1
attribute @s minecraft:spawn_reinforcements base set 0
data modify storage slf:mob hp set value 600
data modify storage slf:mob atk set value 12
data modify storage slf:mob lv set value 50
data modify storage slf:mob name set value "Humming Lich"
data modify storage slf:mob color set value "dark_purple"
function slf:mob/apply_stats with storage slf:mob
function slf:mob/level_tags
function slf:mob/boss/humming_lich/body
