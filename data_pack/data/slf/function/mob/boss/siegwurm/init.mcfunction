# Runs as the freshly summoned ghast: makes it Siegwurm the Sky Ruler, level 120. The ghast is the invisible, silent hitbox (it still
# moves and attacks like one); what players see is a body in moving parts that follows it (tools/ref_models/siegwurm.json).
function slf:mob/boss/init {id:"siegwurm",name:"Siegwurm the Sky Ruler",color:"aqua",lv:120,scale:1.5,loot:"slf:siegwurm_drops"}
function slf:mob/boss/siegwurm/dress
execute at @s run function slf:mob/boss/siegwurm/body
