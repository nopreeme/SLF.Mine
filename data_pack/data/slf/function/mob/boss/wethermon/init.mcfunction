# Runs as the freshly summoned wither skeleton: makes it Wethermon the Tombguard, level 125. The skeleton is the invisible, silent
# hitbox; what players see is a body in fourteen moving parts that follows it (tools/ref_models/wethermon.json).
function slf:mob/boss/init {id:"wethermon",name:"Wethermon the Tombguard",color:"dark_red",lv:125,scale:1.6,loot:"slf:boss/wethermon"}
function slf:mob/boss/wethermon/dress
execute at @s run function slf:mob/boss/wethermon/body
