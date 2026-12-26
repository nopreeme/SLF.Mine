# Runs as Wethermon: only its body (mob/boss/wethermon/body) is seen and heard. Its blade and plates are part of that body, so the
# skeleton carries nothing; it is as strong and as hard to hurt as with a netherite sword and armour.
data merge entity @s {Silent:1b,NoAI:0b}
data modify entity @s equipment set value {}
# (Players were already sent the sword it spawned with; only another item takes that away again: a stick that can't be seen.)
item replace entity @s weapon.mainhand with minecraft:stick[minecraft:item_model="slf:nothing"]
data merge entity @s {drop_chances:{mainhand:0f}}
effect give @s minecraft:invisibility infinite 0 true
attribute @s minecraft:attack_damage base set 23
attribute @s minecraft:armor base set 20
attribute @s minecraft:armor_toughness base set 12
attribute @s minecraft:knockback_resistance base set 1
# Seconds until its next special attack, and which one was last (1 Wind Slash, 2 Nimbus Fist, 0 Thunderclap)
scoreboard players set @s slf.timer 3
scoreboard players set @s slf.frame 0
