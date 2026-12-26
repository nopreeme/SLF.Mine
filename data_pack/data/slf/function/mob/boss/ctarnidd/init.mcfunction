# Runs as the freshly summoned elder guardian: makes it Ctarnidd of the Abyss, level 110. The elder guardian is the invisible, silent hitbox (it still
# moves and attacks like one); what players see is a body in moving parts that follows it (tools/ref_models/ctarnidd.json).
function slf:mob/boss/init {id:"ctarnidd",name:"Ctarnidd of the Abyss",color:"dark_blue",lv:110,scale:2.0,loot:"slf:ctarnidd_drops"}
function slf:mob/boss/ctarnidd/dress
execute at @s run function slf:mob/boss/ctarnidd/body
