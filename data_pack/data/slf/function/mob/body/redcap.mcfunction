# Runs as a Redcap Goblin, at it: gives it its visible body. The zombie itself becomes an invisible hitbox and one 3D model (an item
# display, tools/gen_mob_models.py) rides on it, walking and swinging with it (mob/body/step). What it wears and holds is
# invisible too: the head item keeps it from burning by day and the weapon still counts in a fight. Its armour value is
# what the leather it used to wear gave. Called by mob/red_hat_goblin/convert, and by mob/tick for those from before the model existed.
tag @s add slf.bodied
effect give @s minecraft:invisibility infinite 0 true
item replace entity @s armor.head with minecraft:paper[minecraft:item_model="slf:nothing"]
item replace entity @s armor.chest with minecraft:air
item replace entity @s armor.legs with minecraft:air
item replace entity @s armor.feet with minecraft:air
item replace entity @s weapon.mainhand with minecraft:iron_axe[minecraft:item_model="slf:nothing",minecraft:item_name="Redcap Iron Axe"]
item replace entity @s weapon.offhand with minecraft:air
data merge entity @s {CanPickUpLoot:0b}
attribute @s minecraft:armor base set 8
summon minecraft:item_display ~ ~ ~ {Tags:["slf.mob_body","slf.body_red_hat_goblin","slf.walker","slf.body_new"],item_display:"none",item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"slf:red_hat_goblin"}},transformation:{left_rotation:[0f,1f,0f,0f],right_rotation:[0f,0f,0f,1f],translation:[0f,-0.79f,0f],scale:[0.84f,0.84f,0.84f]}}
ride @e[tag=slf.body_new,distance=..2,limit=1,sort=nearest] mount @s
tag @e[tag=slf.body_new] remove slf.body_new
function slf:mob/body/name
