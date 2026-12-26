# Runs as the freshly summoned wolf: makes it Lycagon the Nightslayer, level 115. The wolf is the invisible, silent hitbox; what players
# see is a body in sixteen moving parts that follows it (tools/ref_models/lycagon.json).
data merge entity @s {variant:"minecraft:black"}
tag @s add slf.night_boss
function slf:mob/boss/init {id:"lycagon",name:"Lycagon the Nightslayer",color:"dark_purple",lv:115,scale:3.0,loot:"slf:boss/lycagon"}
# A wolf resets its base max health to 8 whenever its data is loaded (mob/boss/lycagon/hunt writes it every second),
# so Lycagon's health is a modifier on top of that base: 8 + 452 = 460 (4 x level 115).
attribute @s minecraft:max_health base set 8
attribute @s minecraft:max_health modifier add slf:lycagon_health 452 add_value
effect give @s minecraft:instant_health 1 7 true
function slf:mob/boss/lycagon/dress
execute at @s run function slf:mob/boss/lycagon/body
