# Runs as a Redcap Goblin, at it: gives it its visible body. The zombie itself becomes an invisible hitbox and six item displays ride
# on it, one for each part that moves (mob/rig/red_hat_goblin, tools/gen_mob_anim.py). What it wears and holds is
# invisible too: the head item keeps it from burning by day. The weapon adds no damage: its attack is what its level says (apply_stats). Its armour value is
# what the leather it used to wear gave. Called by mob/red_hat_goblin/convert, and by mob/tick for those from before the model existed.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
item replace entity @s armor.head with minecraft:paper[minecraft:item_model="slf:nothing"]
item replace entity @s armor.chest with minecraft:air
item replace entity @s armor.legs with minecraft:air
item replace entity @s armor.feet with minecraft:air
item replace entity @s weapon.mainhand with minecraft:iron_axe[minecraft:item_model="slf:nothing",minecraft:attribute_modifiers=[],minecraft:item_name="Redcap Iron Axe"]
item replace entity @s weapon.offhand with minecraft:air
data merge entity @s {CanPickUpLoot:0b}
attribute @s minecraft:armor base set 8
function slf:mob/rig/red_hat_goblin/body
function slf:mob/body/name
