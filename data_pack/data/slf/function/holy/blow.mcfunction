# As a player: are their blows holy? Returns 1 if so. Holy are: the Priest's line and the Holy Knight's, whoever drank Holy Water, a weapon
# with Smite, and the Holy Spear Caledfwlch. The enchantment slf:miasma_body asks for the same things: change both together.
execute if score @s slf.holy matches 1.. run return 1
execute if entity @s[tag=slf.was_holy_knight] run return 1
execute if entity @s[tag=slf.was_paladin] run return 1
execute if entity @s[tag=slf.was_priest] run return 1
execute if entity @s[tag=slf.was_cleric] run return 1
execute if items entity @s weapon.mainhand *[minecraft:enchantments~[{enchantments:"minecraft:smite"}]] run return 1
execute if items entity @s weapon.mainhand *[minecraft:custom_data~{slf:{weapon:"caledfwlch"}}] run return 1
return 0
