# Runs as General Dullahan, at it: gives it its visible body. The zombie itself becomes an invisible hitbox, and ten item displays
# ride on it, one for each part that moves (mob/rig/general_dullahan, tools/gen_mob_anim.py). The head item keeps it from burning.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
item replace entity @s armor.head with minecraft:paper[minecraft:item_model="slf:nothing"]
item replace entity @s armor.chest with minecraft:air
item replace entity @s armor.legs with minecraft:air
item replace entity @s armor.feet with minecraft:air
item replace entity @s weapon.mainhand with minecraft:air
item replace entity @s weapon.offhand with minecraft:air
function slf:mob/rig/general_dullahan/body
function slf:mob/body/name
